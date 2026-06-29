from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from users.models import UserRole
from wallet.models import Wallet
from products.models import Store, Product
from orders.models import Voucher, Promo
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed demo data: accounts, store, products, voucher, promo'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding demo data...')

        # --- ADMIN ---
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser(
                username='admin',
                email='admin@seapedia.com',
                password='admin123456'
            )
            UserRole.objects.create(user=admin, role='ADMIN')
            self.stdout.write(self.style.SUCCESS('  [OK] Admin: admin / admin123456'))
        else:
            self.stdout.write('  [SKIP] Admin already exists')

        # --- SELLER ---
        if not User.objects.filter(username='seller1').exists():
            seller = User.objects.create_user(
                username='seller1',
                email='seller@seapedia.com',
                password='seller123456'
            )
            UserRole.objects.create(user=seller, role='SELLER')
            self.stdout.write(self.style.SUCCESS('  [OK] Seller: seller1 / seller123456'))
        else:
            seller = User.objects.get(username='seller1')
            self.stdout.write('  [SKIP] Seller already exists')

        # --- BUYER ---
        if not User.objects.filter(username='buyer1').exists():
            buyer = User.objects.create_user(
                username='buyer1',
                email='buyer@seapedia.com',
                password='buyer123456'
            )
            UserRole.objects.create(user=buyer, role='BUYER')
            Wallet.objects.create(buyer=buyer, balance=Decimal('500000'))
            self.stdout.write(self.style.SUCCESS('  [OK] Buyer: buyer1 / buyer123456 (balance: 500.000)'))
        else:
            buyer = User.objects.get(username='buyer1')
            self.stdout.write('  [SKIP] Buyer already exists')

        # --- DRIVER ---
        if not User.objects.filter(username='driver1').exists():
            driver = User.objects.create_user(
                username='driver1',
                email='driver@seapedia.com',
                password='driver123456'
            )
            UserRole.objects.create(user=driver, role='DRIVER')
            self.stdout.write(self.style.SUCCESS('  [OK] Driver: driver1 / driver123456'))
        else:
            self.stdout.write('  [SKIP] Driver already exists')

        # --- STORE ---
        if not Store.objects.filter(seller=seller).exists():
            store = Store.objects.create(
                seller=seller,
                name='Toko Demo SEAPEDIA',
                description='Toko demo untuk keperluan testing'
            )
            self.stdout.write(self.style.SUCCESS('  [OK] Store: Toko Demo SEAPEDIA'))
        else:
            store = Store.objects.get(seller=seller)
            self.stdout.write('  [SKIP] Store already exists')

        # --- PRODUCTS ---
        products_data = [
            {'name': 'Laptop Gaming', 'price': Decimal('12000000'), 'stock': 10,
             'description': 'Laptop gaming high performance'},
            {'name': 'Mouse Wireless', 'price': Decimal('250000'), 'stock': 50,
             'description': 'Mouse wireless ergonomis'},
            {'name': 'Keyboard Mechanical', 'price': Decimal('750000'), 'stock': 30,
             'description': 'Keyboard mechanical RGB'},
        ]
        for p in products_data:
            if not Product.objects.filter(store=store, name=p['name']).exists():
                Product.objects.create(store=store, **p)
                self.stdout.write(self.style.SUCCESS(f"  [OK] Product: {p['name']}"))
            else:
                self.stdout.write(f"  [SKIP] Product {p['name']} already exists")

        # --- VOUCHER ---
        if not Voucher.objects.filter(code='DISKON10').exists():
            admin_user = User.objects.get(username='admin')
            Voucher.objects.create(
                code='DISKON10',
                discount_type='PERCENT',
                discount_value=Decimal('10'),
                expiry_date=timezone.now() + timedelta(days=30),
                max_usage=100,
                used_count=0,
                created_by=admin_user
            )
            self.stdout.write(self.style.SUCCESS('  [OK] Voucher: DISKON10 (10% off)'))
        else:
            self.stdout.write('  [SKIP] Voucher already exists')

        # --- PROMO ---
        if not Promo.objects.filter(code='PROMO50K').exists():
            admin_user = User.objects.get(username='admin')
            Promo.objects.create(
                code='PROMO50K',
                discount_type='FIXED',
                discount_value=Decimal('50000'),
                expiry_date=timezone.now() + timedelta(days=30),
                created_by=admin_user
            )
            self.stdout.write(self.style.SUCCESS('  [OK] Promo: PROMO50K (Rp50.000 off)'))
        else:
            self.stdout.write('  [SKIP] Promo already exists')

        self.stdout.write(self.style.SUCCESS('\nSeed complete!'))
        self.stdout.write('\nDemo accounts:')
        self.stdout.write('  Admin  → admin / admin123456')
        self.stdout.write('  Seller → seller1 / seller123456')
        self.stdout.write('  Buyer  → buyer1 / buyer123456  (wallet: Rp500.000)')
        self.stdout.write('  Driver → driver1 / driver123456')
        self.stdout.write('\nDemo voucher: DISKON10 (10%)')
        self.stdout.write('Demo promo:   PROMO50K (Rp50.000 off)')
