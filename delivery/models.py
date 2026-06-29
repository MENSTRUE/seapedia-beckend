from django.db import models
from users.models import User
from orders.models import Order

class JobStatus(models.TextChoices):
    AVAILABLE = 'AVAILABLE', 'Available'
    TAKEN = 'TAKEN', 'Taken'
    COMPLETED = 'COMPLETED', 'Completed'

class DeliveryJob(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='delivery_job')
    driver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='delivery_jobs')
    status = models.CharField(max_length=10, choices=JobStatus.choices, default=JobStatus.AVAILABLE)
    earning = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    taken_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
