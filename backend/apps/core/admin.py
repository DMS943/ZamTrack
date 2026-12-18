"""
Admin configuration for core app.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import UserProfile, AuditLog, SystemSettings


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'User Profile'
    fields = ('role', 'phone_number', 'organization', 'is_active')


class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)


# Re-register the User model with the custom admin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'entity_type', 'action', 'user', 'timestamp')
    list_filter = ('action', 'entity_type', 'timestamp')
    search_fields = ('entity_id', 'user__email')
    readonly_fields = ('id', 'timestamp', 'changes')
    ordering = ['-timestamp']


@admin.register(SystemSettings)
class SystemSettingsAdmin(admin.ModelAdmin):
    fields = ('timezone', 'currency', 'max_shipment_weight_kg', 'default_transit_days', 'enable_notifications')
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
