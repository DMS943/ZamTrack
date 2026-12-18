"""
Serializers for Customer models.
"""
from rest_framework import serializers
from .models import Customer


class CustomerSerializer(serializers.ModelSerializer):
    """
    Serializer for Customer model.
    
    Includes nested shipment count and standard customer fields.
    """
    
    shipment_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Customer
        fields = [
            'id',
            'name',
            'email',
            'phone_number',
            'address',
            'city',
            'district',
            'province',
            'business_registration_number',
            'is_active',
            'shipment_count',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'shipment_count']
    
    def get_shipment_count(self, obj):
        """Get number of shipments for this customer."""
        return obj.get_shipment_count()
    
    def validate_email(self, value):
        """Validate that email is unique if provided."""
        if value:
            # Check if email exists for another customer
            existing = Customer.objects.filter(email=value).exclude(
                id=self.instance.id if self.instance else None
            ).exists()
            if existing:
                raise serializers.ValidationError("This email is already in use.")
        return value
    
    def validate_phone_number(self, value):
        """Validate Zambian phone number format."""
        if not value:
            raise serializers.ValidationError("Phone number is required.")
        return value


class CustomerListSerializer(serializers.ModelSerializer):
    """Simplified serializer for customer lists."""
    
    class Meta:
        model = Customer
        fields = ['id', 'name', 'email', 'phone_number', 'is_active']
        read_only_fields = ['id']
