"""
Serializers for Delivery models.
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import DeliveryAssignment, ProofOfDelivery


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model (nested in deliveries)."""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']
        read_only_fields = ['id']


class DeliveryAssignmentSerializer(serializers.ModelSerializer):
    """
    Serializer for DeliveryAssignment model.
    
    Includes nested operator details and shipment tracking reference.
    """
    
    operator_details = UserSerializer(
        source='operator',
        read_only=True
    )
    shipment_tracking_ref = serializers.CharField(
        source='shipment.tracking_reference',
        read_only=True
    )
    elapsed_time = serializers.SerializerMethodField()
    
    class Meta:
        model = DeliveryAssignment
        fields = [
            'id',
            'shipment',
            'shipment_tracking_ref',
            'operator',
            'operator_details',
            'status',
            'assigned_at',
            'completed_at',
            'notes',
            'elapsed_time',
        ]
        read_only_fields = [
            'id',
            'shipment_tracking_ref',
            'operator_details',
            'assigned_at',
            'elapsed_time',
        ]
    
    def get_elapsed_time(self, obj):
        """Get elapsed time since assignment."""
        elapsed = obj.get_elapsed_time()
        # Return as total seconds for easier client handling
        return int(elapsed.total_seconds())


class ProofOfDeliverySerializer(serializers.ModelSerializer):
    """
    Serializer for ProofOfDelivery model.
    
    Includes nested delivery assignment and shipment details.
    """
    
    delivered_by_user = serializers.CharField(
        source='delivered_by.get_full_name',
        read_only=True
    )
    shipment_tracking_ref = serializers.CharField(
        source='shipment.tracking_reference',
        read_only=True
    )
    operator_name = serializers.CharField(
        source='delivery_assignment.operator.get_full_name',
        read_only=True
    )
    
    class Meta:
        model = ProofOfDelivery
        fields = [
            'id',
            'shipment',
            'shipment_tracking_ref',
            'delivery_assignment',
            'delivered_by',
            'delivered_by_user',
            'operator_name',
            'recipient_name',
            'signature_data',
            'delivery_notes',
            'timestamp',
        ]
        read_only_fields = [
            'id',
            'shipment_tracking_ref',
            'delivered_by_user',
            'operator_name',
            'timestamp',
        ]
    
    def validate_signature_data(self, value):
        """Validate signature data is proper base64."""
        if value:
            import base64
            try:
                base64.b64decode(value, validate=True)
            except Exception as e:
                raise serializers.ValidationError(f"Invalid base64 data: {str(e)}")
        return value


class DeliveryAssignmentDetailSerializer(serializers.ModelSerializer):
    """
    Detailed serializer for DeliveryAssignment with proof of delivery.
    """
    
    operator_details = UserSerializer(
        source='operator',
        read_only=True
    )
    shipment_tracking_ref = serializers.CharField(
        source='shipment.tracking_reference',
        read_only=True
    )
    proof_of_delivery = ProofOfDeliverySerializer(
        read_only=True
    )
    elapsed_time = serializers.SerializerMethodField()
    
    class Meta:
        model = DeliveryAssignment
        fields = [
            'id',
            'shipment',
            'shipment_tracking_ref',
            'operator',
            'operator_details',
            'status',
            'assigned_at',
            'completed_at',
            'notes',
            'elapsed_time',
            'proof_of_delivery',
        ]
        read_only_fields = [
            'id',
            'shipment_tracking_ref',
            'operator_details',
            'assigned_at',
            'elapsed_time',
            'proof_of_delivery',
        ]
    
    def get_elapsed_time(self, obj):
        """Get elapsed time since assignment."""
        elapsed = obj.get_elapsed_time()
        return int(elapsed.total_seconds())
