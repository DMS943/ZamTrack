"""
Admin configuration for Customer models.
"""
from django.contrib import admin
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    """Admin interface for Customer model."""
    
    list_display = [
        'name',
        'email',
        'phone_number',
        'city',
        'district',
        'province',
        'is_active',
        'created_at',
    ]
    list_filter = [
        'is_active',
        'province',
        'district',
        'created_at',
    ]
    search_fields = [
        'name',
        'email',
        'phone_number',
        'business_registration_number',
    ]
    readonly_fields = [
        'created_at',
        'updated_at',
        'id',
    ]
    fieldsets = (
        ('Basic Information', {
            'fields': (
                'id',
                'name',
                'email',
                'phone_number',
                'is_active',
            )
        }),
        ('Location', {
            'fields': (
                'address',
                'city',
                'district',
                'province',
            )
        }),
        ('Business Details', {
            'fields': (
                'business_registration_number',
            ),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': (
                'created_at',
                'updated_at',
            ),
            'classes': ('collapse',)
        }),
    )
    ordering = ['-created_at']
    date_hierarchy = 'created_at'
