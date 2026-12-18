"""
Shipment models for ZamTrack.
"""
import uuid
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.validators import MinValueValidator, RegexValidator
from django.core.exceptions import ValidationError


class Shipment(models.Model):
    """
    Core shipment model representing a package or delivery request.
    
    Implements a state machine with valid status transitions.
    """
    
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('PICKED_UP', 'Picked Up'),
        ('IN_TRANSIT', 'In Transit'),
        ('OUT_FOR_DELIVERY', 'Out for Delivery'),
        ('DELIVERED', 'Delivered'),
        ('DELAYED', 'Delayed'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    # Valid status transitions (state machine rules)
    VALID_TRANSITIONS = {
        'PENDING': ['CONFIRMED', 'CANCELLED'],
        'CONFIRMED': ['PICKED_UP', 'CANCELLED'],
        'PICKED_UP': ['IN_TRANSIT', 'DELAYED'],
        'IN_TRANSIT': ['OUT_FOR_DELIVERY', 'DELAYED'],
        'OUT_FOR_DELIVERY': ['DELIVERED', 'DELAYED'],
        'DELIVERED': [],
        'DELAYED': ['IN_TRANSIT', 'OUT_FOR_DELIVERY', 'CANCELLED'],
        'CANCELLED': [],
    }
    
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text='Unique identifier'
    )
    tracking_reference = models.CharField(
        max_length=50,
        unique=True,
        editable=False,
        help_text='Non-sequential tracking reference'
    )
    customer = models.ForeignKey(
        'customers.Customer',
        on_delete=models.PROTECT,
        related_name='shipments',
        help_text='Customer who sent the shipment'
    )
    
    # Sender information
    sender_name = models.CharField(
        max_length=255,
        help_text='Name of sender'
    )
    sender_contact = models.CharField(
        max_length=255,
        blank=True,
        help_text='Contact information for sender'
    )
    sender_phone = models.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r'^\+?260\d{9}$|^09\d{8}$',
                message='Please enter a valid Zambian phone number.',
                code='invalid_phone'
            )
        ],
        help_text='Zambian phone number format'
    )
    
    # Recipient information
    recipient_name = models.CharField(
        max_length=255,
        help_text='Name of recipient'
    )
    recipient_contact = models.CharField(
        max_length=255,
        blank=True,
        help_text='Contact information for recipient'
    )
    recipient_phone = models.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r'^\+?260\d{9}$|^09\d{8}$',
                message='Please enter a valid Zambian phone number.',
                code='invalid_phone'
            )
        ],
        help_text='Zambian phone number format'
    )
    
    # Location information (Zambian context)
    origin = models.CharField(
        max_length=255,
        help_text='Origin location in Zambia'
    )
    destination = models.CharField(
        max_length=255,
        help_text='Destination location in Zambia'
    )
    
    # Shipment details
    description = models.TextField(
        help_text='Description of items being shipped'
    )
    quantity = models.IntegerField(
        validators=[MinValueValidator(1)],
        help_text='Number of items'
    )
    weight_kg = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text='Weight in kilograms'
    )
    
    # Status and tracking
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING',
        help_text='Current shipment status'
    )
    expected_delivery_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Expected delivery date and time'
    )
    actual_delivery_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Actual delivery date and time'
    )
    
    # Audit information
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_shipments',
        help_text='User who created the shipment'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp when shipment was created'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='Last updated timestamp'
    )
    
    class Meta:
        verbose_name = 'Shipment'
        verbose_name_plural = 'Shipments'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tracking_reference']),
            models.Index(fields=['customer']),
            models.Index(fields=['status']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        """Return tracking reference."""
        return f"Shipment {self.tracking_reference}"
    
    def save(self, *args, **kwargs):
        """Generate tracking reference on creation."""
        if not self.tracking_reference:
            # Generate a unique tracking reference
            # Format: ZAM-YYYYMMDD-XXXXX (non-sequential, random suffix)
            import random
            import string
            from datetime import datetime
            
            date_str = datetime.now().strftime('%Y%m%d')
            random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
            self.tracking_reference = f'ZAM-{date_str}-{random_suffix}'
            
            # Ensure uniqueness
            while Shipment.objects.filter(tracking_reference=self.tracking_reference).exists():
                random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
                self.tracking_reference = f'ZAM-{date_str}-{random_suffix}'
        
        super().save(*args, **kwargs)
    
    def clean(self):
        """Validate shipment data."""
        # Phone number validation is handled by field validators
        # Additional business logic validation can go here
        pass
    
    def validate_status_transition(self, new_status):
        """
        Validate that the status transition is allowed.
        
        Args:
            new_status: The status to transition to
            
        Returns:
            bool: True if transition is valid
            
        Raises:
            ValidationError: If transition is invalid
        """
        if new_status not in dict(self.STATUS_CHOICES):
            raise ValidationError(f"Invalid status: {new_status}")
        
        if new_status not in self.VALID_TRANSITIONS.get(self.status, []):
            raise ValidationError(
                f"Cannot transition from {self.status} to {new_status}. "
                f"Valid transitions: {', '.join(self.VALID_TRANSITIONS.get(self.status, []))}"
            )
        
        return True
    
    def get_status_display_extended(self):
        """
        Get extended status display with additional information.
        
        Returns:
            str: Human-readable status with context
        """
        status_dict = dict(self.STATUS_CHOICES)
        status_text = status_dict.get(self.status, self.status)
        
        if self.status == 'DELIVERED' and self.actual_delivery_date:
            return f"{status_text} on {self.actual_delivery_date.strftime('%Y-%m-%d %H:%M')}"
        
        if self.status == 'DELAYED':
            return f"{status_text} (Last update: {self.updated_at.strftime('%Y-%m-%d %H:%M')})"
        
        return status_text


class ShipmentEvent(models.Model):
    """
    Event log for tracking all significant changes to a shipment.
    
    Records status changes, notes, and assignments.
    """
    
    EVENT_TYPE_CHOICES = [
        ('status_change', 'Status Change'),
        ('note_added', 'Note Added'),
        ('assignment_changed', 'Assignment Changed'),
    ]
    
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text='Unique identifier'
    )
    shipment = models.ForeignKey(
        Shipment,
        on_delete=models.CASCADE,
        related_name='events',
        help_text='Associated shipment'
    )
    event_type = models.CharField(
        max_length=20,
        choices=EVENT_TYPE_CHOICES,
        help_text='Type of event'
    )
    previous_status = models.CharField(
        max_length=20,
        choices=Shipment.STATUS_CHOICES,
        null=True,
        blank=True,
        help_text='Previous status (for status_change events)'
    )
    new_status = models.CharField(
        max_length=20,
        choices=Shipment.STATUS_CHOICES,
        null=True,
        blank=True,
        help_text='New status (for status_change events)'
    )
    notes = models.TextField(
        blank=True,
        help_text='Additional notes or description'
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='shipment_events',
        help_text='User who created this event'
    )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp when event was created'
    )
    
    class Meta:
        verbose_name = 'Shipment Event'
        verbose_name_plural = 'Shipment Events'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['shipment']),
            models.Index(fields=['event_type']),
            models.Index(fields=['timestamp']),
        ]
    
    def __str__(self):
        """Return event description."""
        if self.event_type == 'status_change':
            return f"{self.shipment.tracking_reference}: {self.previous_status} → {self.new_status}"
        elif self.event_type == 'note_added':
            return f"{self.shipment.tracking_reference}: Note added"
        elif self.event_type == 'assignment_changed':
            return f"{self.shipment.tracking_reference}: Assignment changed"
        return f"{self.shipment.tracking_reference}: {self.event_type}"
