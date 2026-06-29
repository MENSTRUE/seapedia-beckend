from django.db import models
from users.models import User

class Wallet(models.Model):
    buyer = models.OneToOneField(User, on_delete=models.CASCADE, related_name='wallet')
    balance = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    updated_at = models.DateTimeField(auto_now=True)

class TransactionType(models.TextChoices):
    TOPUP = 'TOPUP', 'Top Up'
    DEBIT = 'DEBIT', 'Debit'
    REFUND = 'REFUND', 'Refund'

class WalletTransaction(models.Model):
    wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE, related_name='transactions')
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    transaction_type = models.CharField(max_length=10, choices=TransactionType.choices)
    description = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
