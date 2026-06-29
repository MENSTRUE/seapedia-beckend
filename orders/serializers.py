from rest_framework import serializers
from .models import (DeliveryAddress, Cart, CartItem, Order, OrderItem,
                     OrderStatusHistory, Voucher, Promo, SellerIncome)
from products.serializers import ProductSerializer

class DeliveryAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeliveryAddress
        fields = ('id', 'label', 'street', 'city', 'province', 'is_default')

class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = CartItem
        fields = ('id', 'product', 'product_id', 'quantity')

class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    store_name = serializers.CharField(source='store.name', read_only=True)

    class Meta:
        model = Cart
        fields = ('id', 'store_name', 'items')

class OrderStatusHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderStatusHistory
        fields = ('status', 'timestamp', 'note')

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ('id', 'product_name', 'price', 'quantity')

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    status_history = OrderStatusHistorySerializer(many=True, read_only=True)
    store_name = serializers.CharField(source='store.name', read_only=True)
    buyer_username = serializers.CharField(source='buyer.username', read_only=True)

    class Meta:
        model = Order
        fields = ('id', 'buyer_username', 'store_name', 'delivery_method',
                  'subtotal', 'discount_amount', 'delivery_fee', 'tax', 'total',
                  'current_status', 'items', 'status_history', 'created_at', 'due_date')

class VoucherSerializer(serializers.ModelSerializer):
    class Meta:
        model = Voucher
        fields = ('id', 'code', 'discount_type', 'discount_value', 'expiry_date', 'max_usage', 'used_count')

class PromoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Promo
        fields = ('id', 'code', 'discount_type', 'discount_value', 'expiry_date')

class SellerIncomeSerializer(serializers.ModelSerializer):
    order_id = serializers.IntegerField(source='order.id', read_only=True)
    class Meta:
        model = SellerIncome
        fields = ('id', 'order_id', 'amount', 'reversed', 'created_at')
