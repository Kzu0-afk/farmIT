from django.contrib import admin
from .models import FarmerProfile, Product, Transaction


@admin.register(FarmerProfile)
class FarmerProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'name', 'location', 'contact_number')
    search_fields = ('user__username', 'name', 'location')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'product_name', 'farmer', 'price', 'quantity', 'location', 'mode_of_payment', 'created_at'
    )
    list_filter = ('location', 'mode_of_payment', 'created_at')
    search_fields = ('product_name', 'description', 'farmer__user__username')


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'buyer_name', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('buyer_name', 'product__product_name')


