from __future__ import annotations

from django.conf import settings
from django.db import models
from django.contrib.auth.models import User


class FarmerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='farmer_profile')
    name = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    contact_number = models.CharField(max_length=50)

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.name} ({self.user.username})"


class Product(models.Model):
    farmer = models.ForeignKey(FarmerProfile, on_delete=models.CASCADE, related_name='products')
    product_name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    quantity = models.IntegerField()
    description = models.TextField(blank=True)
    # Local image optional; when uploaded to Supabase, store URL in photo_url
    photo = models.ImageField(upload_to='products/', blank=True, null=True)
    photo_url = models.URLField(blank=True)
    location = models.CharField(max_length=255)
    mode_of_payment = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.product_name} - {self.farmer.name}"


class Transaction(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('reserved', 'Reserved'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='transactions')
    buyer_name = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.product.product_name} - {self.buyer_name} ({self.status})"


