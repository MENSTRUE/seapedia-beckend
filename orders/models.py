from django.db import models
from users.models import User
from products.models import Store, Product

class DeliveryMethod(models.TextChoices):
    INSTANT = 'INSTANT', 'Instant'
    NEXT_DAY = 'NEXT_DAY', 'Next Day'
    REGULAR = 'REGULAR', 'Regular'

class OrderStatus(models.TextChoices):
    SEDANG_DIKEMAS = 'SEDANG_DIKEMAS', 'Sedang Dikemas'
    MENUNGGU_PENGIRIM = 'MENUNGGU_PENGIRIM', 'Menunggu Pengirim'
    SEDANG_DIKIRIM = 'SEDANG_DIKIRIM', 'Sedang Dikirim'
    PESANAN_SELESAI = 'PESANAN_SELESAI', 'Pesanan Selesai'
    DIKEMBALIKAN = 'DIKEMBALIKAN', 'Dikembalikan'

class DeliveryAddress(models.Model):
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    label = models.CharField(max_length=50)
    street = models.TextField()
    city = models.CharField(max_length=100)
    province = models.CharField(max_length=100)
    is_default = models.BooleanField(default=False)

class Voucher(models.Model):
    code = models.CharField(max_length=50, unique=True)
    discount_type = models.CharField(max_length=10, choices=[('PERCENT','Percent'),('FIXED','Fixed')])
    discount_value = models.DecimalField(max_digits=12, decimal_places=2)
    expiry_date = models.DateTimeField()
    max_usage = models.PositiveIntegerField(default=1)
    used_count = models.PositiveIntegerField(default=0)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

class Promo(models.Model):
    code = models.CharField(max_length=50, unique=True)
    discount_type = models.CharField(max_length=10, choices=[('PERCENT','Percent'),('FIXED','Fixed')])
    discount_value = models.DecimalField(max_digits=12, decimal_places=2)
    expiry_date = models.DateTimeField()
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

class Cart(models.Model):
    buyer = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    store = models.ForeignKey(Store, on_delete=models.SET_NULL, null=True, blank=True)

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('cart', 'product')

class Order(models.Model):
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    store = models.ForeignKey(Store, on_delete=models.CASCADE)
    address = models.ForeignKey(DeliveryAddress, on_delete=models.SET_NULL, null=True)
    delivery_method = models.CharField(max_length=10, choices=DeliveryMethod.choices)
    subtotal = models.DecimalField(max_digits=14, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    delivery_fee = models.DecimalField(max_digits=14, decimal_places=2)
    tax = models.DecimalField(max_digits=14, decimal_places=2)
    total = models.DecimalField(max_digits=14, decimal_places=2)
    voucher = models.ForeignKey(Voucher, on_delete=models.SET_NULL, null=True, blank=True)
    promo = models.ForeignKey(Promo, on_delete=models.SET_NULL, null=True, blank=True)
    current_status = models.CharField(max_length=20, choices=OrderStatus.choices, default=OrderStatus.SEDANG_DIKEMAS)
    created_at = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField(null=True, blank=True)

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    product_name = models.CharField(max_length=255)  # snapshot
    price = models.DecimalField(max_digits=12, decimal_places=2)  # snapshot
    quantity = models.PositiveIntegerField()

class OrderStatusHistory(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_history')
    status = models.CharField(max_length=20, choices=OrderStatus.choices)
    timestamp = models.DateTimeField(auto_now_add=True)
    note = models.CharField(max_length=255, blank=True)

class SellerIncome(models.Model):
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='incomes')
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    reversed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
