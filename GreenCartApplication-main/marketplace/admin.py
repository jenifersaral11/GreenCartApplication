from django.contrib import admin
from .models import Product, Order, Cart

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'farmer', 'price', 'quantity', 'unit', 'is_available', 'created_at')
    list_filter = ('is_available', 'unit', 'created_at')
    search_fields = ('name', 'description', 'farmer__username')
    list_editable = ('price', 'quantity', 'is_available')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'product', 'quantity', 'total_price', 'status', 'ordered_at')
    list_filter = ('status', 'ordered_at')
    search_fields = ('customer__username', 'product__name')
    list_editable = ('status',)

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('customer', 'product', 'quantity', 'added_at')
    list_filter = ('added_at',)
    search_fields = ('customer__username', 'product__name')