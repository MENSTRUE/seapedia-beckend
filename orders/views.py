from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from django.shortcuts import get_object_or_404
from django.utils import timezone
from decimal import Decimal
from .models import (DeliveryAddress, Cart, CartItem, Order, OrderItem,
                     OrderStatusHistory, Voucher, Promo, SellerIncome,
                     DeliveryMethod, OrderStatus)
from .serializers import (DeliveryAddressSerializer, CartSerializer,
                          OrderSerializer, VoucherSerializer, PromoSerializer,
                          SellerIncomeSerializer)
from products.models import Product
from wallet.models import Wallet, WalletTransaction, TransactionType
from users.permissions import IsBuyer, IsSeller, IsAdmin
from delivery.models import DeliveryJob

DELIVERY_FEES = {
    DeliveryMethod.INSTANT: Decimal('25000'),
    DeliveryMethod.NEXT_DAY: Decimal('15000'),
    DeliveryMethod.REGULAR: Decimal('9000'),
}

SLA_DAYS = {
    DeliveryMethod.INSTANT: 1,
    DeliveryMethod.NEXT_DAY: 2,
    DeliveryMethod.REGULAR: 5,
}

class AddressListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsBuyer]
    serializer_class = DeliveryAddressSerializer

    def get_queryset(self):
        return DeliveryAddress.objects.filter(buyer=self.request.user)

    def perform_create(self, serializer):
        is_default = self.request.data.get('is_default', False)
        if is_default:
            DeliveryAddress.objects.filter(buyer=self.request.user).update(is_default=False)
        serializer.save(buyer=self.request.user)

class AddressDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsBuyer]
    serializer_class = DeliveryAddressSerializer

    def get_queryset(self):
        return DeliveryAddress.objects.filter(buyer=self.request.user)

class CartView(APIView):
    permission_classes = [IsBuyer]

    def get(self, request):
        cart, _ = Cart.objects.get_or_create(buyer=request.user)
        return Response(CartSerializer(cart).data)

    def delete(self, request):
        Cart.objects.filter(buyer=request.user).update(store=None)
        CartItem.objects.filter(cart__buyer=request.user).delete()
        return Response({'message': 'Cart cleared'})

class CartItemView(APIView):
    permission_classes = [IsBuyer]

    def post(self, request):
        product_id = request.data.get('product_id')
        quantity = int(request.data.get('quantity', 1))
        product = get_object_or_404(Product, id=product_id)

        cart, _ = Cart.objects.get_or_create(buyer=request.user)

        # Single store rule
        if cart.store and cart.store != product.store:
            return Response({
                'error': 'Cart already has items from another store. Clear cart first.',
                'current_store': cart.store.name,
                'requested_store': product.store.name,
            }, status=400)

        cart.store = product.store
        cart.save()

        item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        if not created:
            item.quantity += quantity
        else:
            item.quantity = quantity
        item.save()
        return Response(CartSerializer(cart).data, status=201)

    def put(self, request, item_id):
        item = get_object_or_404(CartItem, id=item_id, cart__buyer=request.user)
        quantity = int(request.data.get('quantity', 1))
        if quantity <= 0:
            item.delete()
        else:
            item.quantity = quantity
            item.save()
        cart = Cart.objects.get(buyer=request.user)
        return Response(CartSerializer(cart).data)

    def delete(self, request, item_id):
        item = get_object_or_404(CartItem, id=item_id, cart__buyer=request.user)
        item.delete()
        cart = Cart.objects.get(buyer=request.user)
        if not cart.items.exists():
            cart.store = None
            cart.save()
        return Response(CartSerializer(cart).data)

class CheckoutView(APIView):
    permission_classes = [IsBuyer]

    def post(self, request):
        cart = get_object_or_404(Cart, buyer=request.user)
        if not cart.items.exists():
            return Response({'error': 'Cart is empty'}, status=400)

        address_id = request.data.get('address_id')
        delivery_method = request.data.get('delivery_method', 'REGULAR')
        voucher_code = request.data.get('voucher_code')
        promo_code = request.data.get('promo_code')

        address = get_object_or_404(DeliveryAddress, id=address_id, buyer=request.user)

        if delivery_method not in DeliveryMethod.values:
            return Response({'error': 'Invalid delivery method'}, status=400)

        # Calculate subtotal
        subtotal = Decimal('0')
        for item in cart.items.select_related('product').all():
            if item.product.stock < item.quantity:
                return Response({'error': f'Insufficient stock for {item.product.name}'}, status=400)
            subtotal += item.product.price * item.quantity

        # Discount
        discount_amount = Decimal('0')
        voucher_obj = None
        promo_obj = None

        if voucher_code:
            try:
                voucher_obj = Voucher.objects.get(code=voucher_code)
                now = timezone.now()
                if voucher_obj.expiry_date < now:
                    return Response({'error': 'Voucher expired'}, status=400)
                if voucher_obj.used_count >= voucher_obj.max_usage:
                    return Response({'error': 'Voucher usage limit reached'}, status=400)
                if voucher_obj.discount_type == 'PERCENT':
                    discount_amount += subtotal * voucher_obj.discount_value / 100
                else:
                    discount_amount += voucher_obj.discount_value
            except Voucher.DoesNotExist:
                return Response({'error': 'Invalid voucher code'}, status=400)

        if promo_code:
            try:
                promo_obj = Promo.objects.get(code=promo_code)
                if promo_obj.expiry_date < timezone.now():
                    return Response({'error': 'Promo expired'}, status=400)
                if promo_obj.discount_type == 'PERCENT':
                    discount_amount += subtotal * promo_obj.discount_value / 100
                else:
                    discount_amount += promo_obj.discount_value
            except Promo.DoesNotExist:
                return Response({'error': 'Invalid promo code'}, status=400)

        delivery_fee = DELIVERY_FEES[delivery_method]
        after_discount = max(subtotal - discount_amount, Decimal('0'))
        tax = after_discount * Decimal('0.12')
        total = after_discount + tax + delivery_fee

        # Check wallet balance
        wallet = get_object_or_404(Wallet, buyer=request.user)
        if wallet.balance < total:
            return Response({'error': f'Insufficient balance. Need Rp{total:,.0f}, have Rp{wallet.balance:,.0f}'}, status=400)

        # Create order
        due_days = SLA_DAYS[delivery_method]
        due_date = timezone.now() + timezone.timedelta(days=due_days)

        order = Order.objects.create(
            buyer=request.user,
            store=cart.store,
            address=address,
            delivery_method=delivery_method,
            subtotal=subtotal,
            discount_amount=discount_amount,
            delivery_fee=delivery_fee,
            tax=tax,
            total=total,
            voucher=voucher_obj,
            promo=promo_obj,
            current_status=OrderStatus.SEDANG_DIKEMAS,
            due_date=due_date,
        )

        # Create order items + reduce stock
        for item in cart.items.select_related('product').all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                product_name=item.product.name,
                price=item.product.price,
                quantity=item.quantity,
            )
            item.product.stock -= item.quantity
            item.product.save()

        # Status history
        OrderStatusHistory.objects.create(order=order, status=OrderStatus.SEDANG_DIKEMAS, note='Order created')

        # Debit wallet
        wallet.balance -= total
        wallet.save()
        WalletTransaction.objects.create(
            wallet=wallet, amount=total,
            transaction_type=TransactionType.DEBIT,
            description=f'Order #{order.id}'
        )

        # Update voucher usage
        if voucher_obj:
            voucher_obj.used_count += 1
            voucher_obj.save()

        # Seller income record
        seller = cart.store.seller
        SellerIncome.objects.create(seller=seller, order=order, amount=total - delivery_fee)

        # Clear cart
        cart.items.all().delete()
        cart.store = None
        cart.save()

        return Response(OrderSerializer(order).data, status=201)

class CheckoutPreviewView(APIView):
    """Preview checkout totals before confirming"""
    permission_classes = [IsBuyer]

    def post(self, request):
        cart = get_object_or_404(Cart, buyer=request.user)
        delivery_method = request.data.get('delivery_method', 'REGULAR')
        voucher_code = request.data.get('voucher_code')
        promo_code = request.data.get('promo_code')

        subtotal = sum(i.product.price * i.quantity for i in cart.items.select_related('product').all())
        subtotal = Decimal(str(subtotal))
        discount_amount = Decimal('0')

        if voucher_code:
            try:
                v = Voucher.objects.get(code=voucher_code)
                if v.discount_type == 'PERCENT':
                    discount_amount += subtotal * v.discount_value / 100
                else:
                    discount_amount += v.discount_value
            except Voucher.DoesNotExist:
                pass

        if promo_code:
            try:
                p = Promo.objects.get(code=promo_code)
                if p.discount_type == 'PERCENT':
                    discount_amount += subtotal * p.discount_value / 100
                else:
                    discount_amount += p.discount_value
            except Promo.DoesNotExist:
                pass

        delivery_fee = DELIVERY_FEES.get(delivery_method, Decimal('9000'))
        after_discount = max(subtotal - discount_amount, Decimal('0'))
        tax = after_discount * Decimal('0.12')
        total = after_discount + tax + delivery_fee

        return Response({
            'subtotal': subtotal,
            'discount_amount': discount_amount,
            'delivery_fee': delivery_fee,
            'tax_12_percent': tax,
            'total': total,
        })

# Buyer order history
class BuyerOrderListView(generics.ListAPIView):
    permission_classes = [IsBuyer]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(buyer=self.request.user).order_by('-created_at')

class BuyerOrderDetailView(generics.RetrieveAPIView):
    permission_classes = [IsBuyer]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(buyer=self.request.user)

# Seller order management
class SellerOrderListView(generics.ListAPIView):
    permission_classes = [IsSeller]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(store__seller=self.request.user).order_by('-created_at')

class SellerProcessOrderView(APIView):
    permission_classes = [IsSeller]

    def post(self, request, order_id):
        order = get_object_or_404(Order, id=order_id, store__seller=request.user)
        if order.current_status != OrderStatus.SEDANG_DIKEMAS:
            return Response({'error': f'Cannot process order with status {order.current_status}'}, status=400)
        order.current_status = OrderStatus.MENUNGGU_PENGIRIM
        order.save()
        OrderStatusHistory.objects.create(order=order, status=OrderStatus.MENUNGGU_PENGIRIM, note='Seller processed order')
        # Create delivery job
        DeliveryJob.objects.get_or_create(order=order, defaults={'earning': DELIVERY_FEES[order.delivery_method] * Decimal('0.7')})
        return Response(OrderSerializer(order).data)

class SellerIncomeView(APIView):
    permission_classes = [IsSeller]

    def get(self, request):
        incomes = SellerIncome.objects.filter(seller=request.user, reversed=False)
        total = sum(i.amount for i in incomes)
        return Response({
            'total_income': total,
            'transactions': SellerIncomeSerializer(incomes, many=True).data
        })

# Voucher & Promo (Admin)
class VoucherListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdmin]
    serializer_class = VoucherSerializer
    queryset = Voucher.objects.all()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class PromoListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdmin]
    serializer_class = PromoSerializer
    queryset = Promo.objects.all()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class VoucherPublicListView(generics.ListAPIView):
    permission_classes = []
    serializer_class = VoucherSerializer
    queryset = Voucher.objects.all()

class PromoPublicListView(generics.ListAPIView):
    permission_classes = []
    serializer_class = PromoSerializer
    queryset = Promo.objects.all()
