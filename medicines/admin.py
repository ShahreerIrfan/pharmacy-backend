from django.contrib import admin
from .models import Medicine, Category, Brand, Supplier


@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ['name', 'generic_name', 'category', 'brand', 'price', 'stock_quantity', 'status', 'prescription_required']
    list_filter = ['status', 'category', 'dosage_form', 'prescription_required']
    search_fields = ['name', 'generic_name', 'sku']
    ordering = ['name']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active']
    prepopulated_fields = {'slug': ('name',)}


admin.site.register(Brand)
admin.site.register(Supplier)
