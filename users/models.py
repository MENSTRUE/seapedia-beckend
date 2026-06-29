from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    email = models.EmailField(unique=True)

    class Meta:
        db_table = 'users'

class RoleChoices(models.TextChoices):
    ADMIN = 'ADMIN', 'Admin'
    SELLER = 'SELLER', 'Seller'
    BUYER = 'BUYER', 'Buyer'
    DRIVER = 'DRIVER', 'Driver'

class UserRole(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='roles')
    role = models.CharField(max_length=10, choices=RoleChoices.choices)

    class Meta:
        unique_together = ('user', 'role')
        db_table = 'user_roles'

    def __str__(self):
        return f"{self.user.username} - {self.role}"
