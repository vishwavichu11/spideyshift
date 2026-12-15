from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class ShiftRecord(models.Model):
    PLATFORM_CHOICES = [
        ('Zomato', 'Zomato'),
        ('Zepto', 'Zepto'),
        ('Swiggy', 'Swiggy'),
        ('Rapido', 'Rapido'),
        ('Instamart', 'Instamart'),
        ('Shadowfax', 'Shadowfax'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="shifts", null=True, blank=True)
    platform = models.CharField(max_length=30, choices=PLATFORM_CHOICES)
    zone = models.CharField(max_length=100)
    orders_count = models.PositiveIntegerField()
    base_pay = models.DecimalField(max_digits=8, decimal_places=2)
    tips = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    ev_rent = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    battery_swap = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    bonus = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    net_profit = models.DecimalField(max_digits=8, decimal_places=2)
    shift_date = models.DateField(default=timezone.localdate)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-shift_date', '-created_at']

    def __str__(self):
        return f"{self.platform} ({self.zone}) - ₹{self.net_profit} on {self.shift_date}"