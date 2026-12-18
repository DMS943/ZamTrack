"""
Core models for ZamTrack.
"""
import uuid
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator


# Enforce email uniqueness by overriding the User model
User._meta.get_field('email')._unique = True


class UserProfile(models.Model):
    """Extended user profile with role information."""
    
    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('operations_manager', 'Operations Manager'),
        ('delivery_operator', 'Delivery Operator'),
        ('customer', 'Customer'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')
    phone_number = models.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r'^\+?260\d{9}$|^\d{9,10}$',
                message='Please enter a valid Zambian phone number.',
                code='invalid_phone'
            )
        ],
        blank=True,
        help_text='Zambian phone number format: +260978123456 or 0978123456'
    )
    organization = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.email} ({self.get_role_display()})"


class AuditLog(models.Model):
    """
    Audit trail for tracking all changes to important entities.
    """
    ACTION_CHOICES = [
        ('create', 'Created'),
        ('update', 'Updated'),
        ('delete', 'Deleted'),
        ('status_change', 'Status Changed'),
        ('assignment', 'Assignment'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    entity_type = models.CharField(max_length=100)
    entity_id = models.CharField(max_length=100)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    changes = models.JSONField(null=True, blank=True, help_text='JSON representation of changes')
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Audit Log'
        verbose_name_plural = 'Audit Logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['entity_type', 'entity_id']),
            models.Index(fields=['user']),
            models.Index(fields=['timestamp']),
        ]
    
    def __str__(self):
        return f"{self.action} on {self.entity_type} {self.entity_id}"


class SystemSettings(models.Model):
    """
    Global system settings for the application.
    """
    timezone = models.CharField(
        max_length=50,
        default='Africa/Lusaka',
        help_text='Default timezone for the system'
    )
    currency = models.CharField(
        max_length=3,
        default='ZMW',
        help_text='Default currency (Zambian Kwacha)'
    )
    max_shipment_weight_kg = models.FloatField(
        default=1000,
        help_text='Maximum weight per shipment in kg'
    )
    default_transit_days = models.IntegerField(
        default=3,
        help_text='Default transit days for delivery'
    )
    enable_notifications = models.BooleanField(
        default=True,
        help_text='Enable email/SMS notifications'
    )
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'System Settings'
        verbose_name_plural = 'System Settings'
    
    def __str__(self):
        return 'System Settings'
