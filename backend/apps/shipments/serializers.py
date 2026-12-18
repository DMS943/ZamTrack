"""
Serializers for Shipment models.
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.exceptions import ValidationError as DjangoValidationError
from .models import Shipment, ShipmentEvent


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model (nested in shipments)."""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']
        read_only_fields = ['id']


class ShipmentEventSerializer(serializers.ModelSerializer):
    """
    Serializer for ShipmentEvent model.
    
    Read-only for maintaining event history integrity.
    """
    
    created_by_user = serializers.CharField(
        source='created_by.get_full_name',
        read_only=True,
        label='Created by'
    )
    event_type_display = serializers.CharField(
        source='get_event_type_display',
        read_only=True
    )
    
    class Meta:
        model = ShipmentEvent
        fields = [
            'id',
            'shipment',
            'event_type',
            'event_type_display',
            'previous_status',
            'new_status',
            'notes',
            'created_by',
            'created_by_user',
            'timestamp',
        ]
        read_only_fields = ['id', 'shipment', 'created_by', 'timestamp']
    
    def create(self, validated_data):
        """Create a new shipment event."""
        # Set the user if not provided
        if not validated_data.get('created_by'):
            request = self.context.get('request')
            if request and request.user.is_authenticated:
                validated_data['created_by'] = request.user
        
        return super().create(validated_data)


class ShipmentSerializer(serializers.ModelSerializer):
    """
    Serializer for Shipment model.
    
    Includes nested customer information, status display, and computed fields.
    """
    
    customer_name = serializers.CharField(
        source='customer.name',
        read_only=True
    )
    created_by_user = serializers.CharField(
        source='created_by.get_full_name',
        read_only=True,
        label='Created by'
    )
    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )
    days_in_transit = serializers.SerializerMethodField(
        read_only=True,
        label='Days in transit',
        help_text='Number of days since shipment creation'
    )
    events = ShipmentEventSerializer(
        many=True,
        read_only=True,
        label='Shipment events'
    )
    
    class Meta:
        model = Shipment
        fields = [
            'id',
            'tracking_reference',
            'customer',
            'customer_name',
            'sender_name',
            'sender_contact',
            'sender_phone',
            'recipient_name',
            'recipient_contact',
            'recipient_phone',
            'origin',
            'destination',
            'description',
            'quantity',
            'weight_kg',
            'status',
            'status_display',
            'expected_delivery_date',
            'actual_delivery_date',
            'created_by',
            'created_by_user',
            'created_at',
            'updated_at',
            'days_in_transit',
            'events',
        ]
        read_only_fields = [
            'id',
            'tracking_reference',
            'customer_name',
            'created_by_user',
            'status_display',
            'days_in_transit',
            'events',
            'created_at',
            'updated_at',
        ]
    
    def validate_status(self, value):
        """Validate status is in allowed choices."""
        valid_statuses = dict(Shipment.STATUS_CHOICES).keys()
        if value not in valid_statuses:
            raise serializers.ValidationError(f"Invalid status: {value}")
        return value
    
    def validate_expected_delivery_date(self, value):
        """
        Validate that expected delivery date is in the future.
        
        Args:
            value: Expected delivery date value
        
        Returns:
            value: Validated value
        
        Raises:
            ValidationError: If date is not in the future
        """
        if value and value < timezone.now():
            raise serializers.ValidationError(
                'Expected delivery date must be in the future.'
            )
        return value
    
    def validate_weight_kg(self, value):
        """
        Validate weight against system settings.
        
        Currently validates that weight is positive (model validator).
        Can be extended to check against system weight limits.
        
        Args:
            value: Weight value
        
        Returns:
            value: Validated value
        
        Raises:
            ValidationError: If weight exceeds limits
        """
        # Basic validation - weight must be positive (enforced by model)
        if value and value <= 0:
            raise serializers.ValidationError(
                'Weight must be greater than 0.'
            )
        return value
    
    def get_days_in_transit(self, obj):
        """
        Compute days since shipment was created.
        
        Returns the number of days since the shipment was created.
        
        Args:
            obj: Shipment instance
        
        Returns:
            int: Number of days in transit
        """
        if obj.created_at:
            delta = timezone.now() - obj.created_at
            return delta.days
        return None
    
    def get_customer_details(self, obj):
        """
        Get nested customer details.
        
        Returns customer information for the shipment.
        
        Args:
            obj: Shipment instance
        
        Returns:
            dict: Customer details
        """
        if obj.customer:
            return {
                'id': str(obj.customer.id),
                'name': obj.customer.name,
                'email': obj.customer.email,
                'phone': obj.customer.phone_number,
            }
        return None
    
    def get_created_by_details(self, obj):
        """
        Get nested created_by user details.
        
        Returns user information for who created the shipment.
        
        Args:
            obj: Shipment instance
        
        Returns:
            dict: User details
        """
        if obj.created_by:
            return {
                'id': obj.created_by.id,
                'username': obj.created_by.username,
                'full_name': obj.created_by.get_full_name(),
                'email': obj.created_by.email,
            }
        return None
    
    def create(self, validated_data):
        """Create a new shipment."""
        # Set the user if not provided
        if not validated_data.get('created_by'):
            request = self.context.get('request')
            if request and request.user.is_authenticated:
                validated_data['created_by'] = request.user
        
        shipment = super().create(validated_data)
        
        # Create initial ShipmentEvent
        ShipmentEvent.objects.create(
            shipment=shipment,
            event_type='status_change',
            previous_status=None,
            new_status='PENDING',
            notes='Shipment created',
            created_by=validated_data.get('created_by')
        )
        
        return shipment
    
    def update(self, instance, validated_data):
        """Update shipment and create events for status changes."""
        old_status = instance.status
        new_status = validated_data.get('status', old_status)
        
        # Validate status transition
        if new_status != old_status:
            try:
                instance.validate_status_transition(new_status)
            except DjangoValidationError as e:
                raise serializers.ValidationError({'status': str(e)})
        
        # Update instance
        shipment = super().update(instance, validated_data)
        
        # Create ShipmentEvent for status change
        if new_status != old_status:
            request = self.context.get('request')
            user = request.user if request and request.user.is_authenticated else None
            
            ShipmentEvent.objects.create(
                shipment=shipment,
                event_type='status_change',
                previous_status=old_status,
                new_status=new_status,
                notes=f'Status changed from {old_status} to {new_status}',
                created_by=user
            )
        
        return shipment


class ShipmentListSerializer(serializers.ModelSerializer):
    """Simplified serializer for shipment lists."""
    
    customer_name = serializers.CharField(
        source='customer.name',
        read_only=True
    )
    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )
    
    class Meta:
        model = Shipment
        fields = [
            'id',
            'tracking_reference',
            'customer_name',
            'recipient_name',
            'origin',
            'destination',
            'status',
            'status_display',
            'expected_delivery_date',
            'created_at',
        ]
        read_only_fields = ['id', 'tracking_reference', 'customer_name', 'status_display', 'created_at']
