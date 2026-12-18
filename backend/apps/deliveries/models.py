"""
Delivery models for ZamTrack.
"""
import uuid
import base64
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import timedelta


class DeliveryAssignment(models.Model):
    """
    Model representing assignment of a shipment to a delivery operator.
    
    Tracks which operator is responsible for delivering a specific shipment.
    """
    
    STATUS_CHOICES = [
        ('ASSIGNED', 'Assigned'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    ]
    
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text='Unique identifier'
    )
    shipment = models.OneToOneField(
        'shipments.Shipment',
        on_delete=models.CASCADE,
        related_name='delivery_assignment',
        help_text='Associated shipment (one per shipment)'
    )
    operator = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='delivery_assignments',
        limit_choices_to={'profile__role': 'delivery_operator'},
        help_text='Delivery operator assigned to this shipment'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='ASSIGNED',
        help_text='Current delivery status'
    )
    assigned_at = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp when assignment was created'
    )
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Timestamp when delivery was completed'
    )
    notes = models.TextField(
        blank=True,
        help_text='Delivery notes or comments'
    )
    
    class Meta:
        verbose_name = 'Delivery Assignment'
        verbose_name_plural = 'Delivery Assignments'
        ordering = ['-assigned_at']
        indexes = [
            models.Index(fields=['operator']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        """Return assignment description."""
        operator_name = self.operator.get_full_name() if self.operator else 'Unassigned'
        return f"{self.shipment.tracking_reference} → {operator_name}"
    
    def complete(self, notes=''):
        """
        Mark delivery as completed.
        
        Args:
            notes: Optional notes about the completion
        """
        if self.status == 'COMPLETED':
            raise ValidationError("Delivery is already completed.")
        
        self.status = 'COMPLETED'
        self.completed_at = timezone.now()
        
        if notes:
            self.notes = notes
        
        self.save()
        
        # Update shipment status
        self.shipment.status = 'DELIVERED'
        self.shipment.actual_delivery_date = timezone.now()
        self.shipment.save()
    
    def fail(self, notes=''):
        """
        Mark delivery as failed.
        
        Args:
            notes: Reason for failure
        """
        if self.status == 'COMPLETED':
            raise ValidationError("Cannot fail a completed delivery.")
        
        self.status = 'FAILED'
        
        if notes:
            self.notes = notes
        
        self.save()
        
        # Update shipment status to DELAYED
        self.shipment.status = 'DELAYED'
        self.shipment.save()
    
    def get_elapsed_time(self):
        """
        Calculate elapsed time since assignment.
        
        Returns:
            timedelta: Time since assignment, or time until completion if completed
        """
        if self.completed_at:
            return self.completed_at - self.assigned_at
        return timezone.now() - self.assigned_at


class ProofOfDelivery(models.Model):
    """
    Model representing proof of delivery with signature and recipient information.
    """
    
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text='Unique identifier'
    )
    shipment = models.OneToOneField(
        'shipments.Shipment',
        on_delete=models.CASCADE,
        related_name='proof_of_delivery',
        help_text='Associated shipment (one per shipment)'
    )
    delivery_assignment = models.OneToOneField(
        DeliveryAssignment,
        on_delete=models.CASCADE,
        related_name='proof_of_delivery',
        help_text='Associated delivery assignment'
    )
    delivered_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='proofs_of_delivery',
        help_text='Delivery operator who delivered the package'
    )
    recipient_name = models.CharField(
        max_length=255,
        help_text='Name of person who received the package'
    )
    signature_data = models.TextField(
        blank=True,
        help_text='Base64 encoded signature image'
    )
    delivery_notes = models.TextField(
        blank=True,
        help_text='Additional delivery notes'
    )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        help_text='Timestamp of delivery'
    )
    
    class Meta:
        verbose_name = 'Proof of Delivery'
        verbose_name_plural = 'Proofs of Delivery'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['shipment']),
            models.Index(fields=['timestamp']),
        ]
    
    def __str__(self):
        """Return proof of delivery description."""
        return f"POD: {self.shipment.tracking_reference} - {self.recipient_name}"
    
    def clean(self):
        """Validate proof of delivery data."""
        # Validate signature data is valid base64 if provided
        if self.signature_data:
            try:
                base64.b64decode(self.signature_data, validate=True)
            except Exception as e:
                raise ValidationError({'signature_data': f'Invalid base64 data: {str(e)}'})
    
    def save(self, *args, **kwargs):
        """Save proof of delivery with validation."""
        self.clean()
        super().save(*args, **kwargs)
