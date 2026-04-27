from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Address, CustomerProfile, StaffProfile, Notification


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['email', 'full_name', 'role', 'phone', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'is_verified']
    search_fields = ['email', 'first_name', 'last_name']
    ordering = ['-created_at']
    fieldsets = UserAdmin.fieldsets + (
        ('Custom Fields', {'fields': ('phone', 'role', 'avatar', 'is_verified')}),
    )


admin.site.register(Address)
admin.site.register(CustomerProfile)
admin.site.register(StaffProfile)
admin.site.register(Notification)
