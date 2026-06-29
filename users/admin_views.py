from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from users.permissions import IsAdmin
from products.models import Store, Product
from orders.models import Order, Voucher, Promo
from delivery.models import DeliveryJob
from django.utils import timezone

User = get_user_model()

class AdminDashboardView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        overdue = Order.objects.filter(
            due_date__lt=timezone.now(),
            current_status__in=['SEDANG_DIKEMAS', 'MENUNGGU_PENGIRIM', 'SEDANG_DIKIRIM']
        )
        return Response({
            'users': User.objects.count(),
            'stores': Store.objects.count(),
            'products': Product.objects.count(),
            'orders': {
                'total': Order.objects.count(),
                'overdue': overdue.count(),
            },
            'vouchers': Voucher.objects.count(),
            'promos': Promo.objects.count(),
            'delivery_jobs': DeliveryJob.objects.count(),
        })

class AdminSimulateDayView(APIView):
    """Simulate next day for overdue testing"""
    permission_classes = [IsAdmin]

    def post(self, request):
        from orders.models import OrderStatus, OrderStatusHistory, SellerIncome
        from wallet.models import Wallet, WalletTransaction, TransactionType
        days = int(request.data.get('days', 1))
        # Find overdue orders
        threshold = timezone.now() - timezone.timedelta(days=days)
        overdue_orders = Order.objects.filter(
            due_date__lt=threshold,
            current_status__in=[
                OrderStatus.SEDANG_DIKEMAS,
                OrderStatus.MENUNGGU_PENGIRIM,
                OrderStatus.SEDANG_DIKIRIM
            ]
        )
        refunded = []
        for order in overdue_orders:
            # Refund buyer
            wallet = Wallet.objects.filter(buyer=order.buyer).first()
            if wallet:
                wallet.balance += order.total
                wallet.save()
                WalletTransaction.objects.create(
                    wallet=wallet, amount=order.total,
                    transaction_type=TransactionType.REFUND,
                    description=f'Auto refund order #{order.id}'
                )
            # Reverse seller income
            SellerIncome.objects.filter(order=order, reversed=False).update(reversed=True)
            # Restore stock
            for item in order.items.select_related('product').all():
                if item.product:
                    item.product.stock += item.quantity
                    item.product.save()
            order.current_status = OrderStatus.DIKEMBALIKAN
            order.save()
            OrderStatusHistory.objects.create(
                order=order, status=OrderStatus.DIKEMBALIKAN,
                note='Auto returned: overdue'
            )
            refunded.append(order.id)
        return Response({'refunded_orders': refunded, 'count': len(refunded)})
