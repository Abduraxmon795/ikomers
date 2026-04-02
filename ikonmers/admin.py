from django.contrib import admin
from django.contrib import admin
from .models import CustomUser, Category, Product
# admin.py
from .models import Order

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'phone', 'is_staff']
# Kategoriyalarni ko'rsatish
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name']

# Mahsulotlarni ko'rsatish (Uzum Market kabi chiroyli ro'yxat bilan)
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'stock', 'category']
    list_editable = ['price', 'stock'] # To'g'ridan-to'g'ri ro'yxatda o'zgartirish imkoniyati
# Register your models here.
from .models import Order

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'full_name', 'phone', 'total_price', 'created_at']
    list_filter = ['created_at']
    search_fields = ['full_name', 'phone']