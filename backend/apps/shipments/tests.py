"""
Tests for Shipment models and serializers.
"""
import pytest
from django.test import TestCase
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone
from apps.customers.models import Customer
from .models import Shipment, ShipmentEvent
from .serializers import ShipmentSerializer, ShipmentEventSerializer


class ShipmentModelTests(TestCase):
    """Tests for Shipment model."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.customer = Customer.objects.create(
            name='Test Customer',
            email='customer@example.com',
            phone_number='+260978123456',
        )
        self.user = User.objects.create_user(
            username='testuser',
            email='user@example.com',
            password='testpass123'
        )
        self.shipment_data = {
            'customer': self.customer,
            'sender_name': 'John Doe',
            'sender_contact': 'john@example.com',
            'sender_phone': '+260978111111',
            'recipient_name': 'Jane Doe',
            'recipient_contact': 'jane@example.com',
            'recipient_phone': '+260978222222',
            'origin': 'Lusaka',
            'destination': 'Kitwe',
            'description': 'Electronics',
            'quantity': 5,
            'weight_kg': 10.5,
            'created_by': self.user,
        }
    
    def test_shipment_creation(self):
        """Test creating a shipment."""
        shipment = Shipment.objects.create(**self.shipment_data)
        self.assertEqual(shipment.sender_name, 'John Doe')
        self.assertEqual(shipment.status, 'PENDING')
        self.assertIsNotNone(shipment.tracking_reference)
    
    def test_tracking_reference_generation(self):
        """Test that tracking reference is auto-generated."""
        shipment = Shipment.objects.create(**self.shipment_data)
        self.assertIsNotNone(shipment.tracking_reference)
        self.assertTrue(shipment.tracking_reference.startswith('ZAM-'))
    
    def test_tracking_reference_unique(self):
        """Test that tracking references are unique."""
        shipment1 = Shipment.objects.create(**self.shipment_data)
        shipment2 = Shipment.objects.create(**self.shipment_data)
        self.assertNotEqual(shipment1.tracking_reference, shipment2.tracking_reference)
    
    def test_shipment_id_is_uuid(self):
        """Test that shipment ID is UUID."""
        shipment = Shipment.objects.create(**self.shipment_data)
        self.assertIsNotNone(shipment.id)
        self.assertEqual(len(str(shipment.id)), 36)
    
    def test_shipment_string_representation(self):
        """Test shipment __str__ method."""
        shipment = Shipment.objects.create(**self.shipment_data)
        self.assertEqual(str(shipment), f"Shipment {shipment.tracking_reference}")
    
    def test_valid_status_transitions(self):
        """Test valid status transitions."""
        shipment = Shipment.objects.create(**self.shipment_data)
        # PENDING -> CONFIRMED is valid
        self.assertTrue(shipment.validate_status_transition('CONFIRMED'))
        self.assertTrue(shipment.validate_status_transition('CANCELLED'))
    
    def test_invalid_status_transitions(self):
        """Test invalid status transitions are rejected."""
        shipment = Shipment.objects.create(**self.shipment_data)
        # PENDING -> IN_TRANSIT is invalid (must go through CONFIRMED, PICKED_UP)
        with self.assertRaises(ValidationError):
            shipment.validate_status_transition('IN_TRANSIT')
    
    def test_complete_status_transition_chain(self):
        """Test a complete chain of status transitions."""
        shipment = Shipment.objects.create(**self.shipment_data)
        transitions = ['CONFIRMED', 'PICKED_UP', 'IN_TRANSIT', 'OUT_FOR_DELIVERY', 'DELIVERED']
        
        for status in transitions:
            self.assertTrue(shipment.validate_status_transition(status))
            shipment.status = status
    
    def test_delivered_status_has_no_valid_transitions(self):
        """Test that DELIVERED status has no further transitions."""
        shipment = Shipment.objects.create(**self.shipment_data)
        shipment.status = 'DELIVERED'
        
        with self.assertRaises(ValidationError):
            shipment.validate_status_transition('CANCELLED')
    
    def test_phone_number_validation(self):
        """Test phone number validation."""
        invalid_data = self.shipment_data.copy()
        invalid_data['sender_phone'] = '123456'
        
        with self.assertRaises(ValidationError):
            shipment = Shipment(**invalid_data)
            shipment.full_clean()
    
    def test_weight_minimum_validation(self):
        """Test weight minimum validation."""
        invalid_data = self.shipment_data.copy()
        invalid_data['weight_kg'] = 0
        
        with self.assertRaises(ValidationError):
            shipment = Shipment(**invalid_data)
            shipment.full_clean()
    
    def test_quantity_minimum_validation(self):
        """Test quantity minimum validation."""
        invalid_data = self.shipment_data.copy()
        invalid_data['quantity'] = 0
        
        with self.assertRaises(ValidationError):
            shipment = Shipment(**invalid_data)
            shipment.full_clean()
    
    def test_timestamps(self):
        """Test that timestamps are set correctly."""
        shipment = Shipment.objects.create(**self.shipment_data)
        self.assertIsNotNone(shipment.created_at)
        self.assertIsNotNone(shipment.updated_at)
    
    def test_cascading_delete_on_customer_delete(self):
        """Test that shipments are protected from customer deletion."""
        shipment = Shipment.objects.create(**self.shipment_data)
        with self.assertRaises(Exception):  # ProtectedError
            self.customer.delete()


class ShipmentEventModelTests(TestCase):
    """Tests for ShipmentEvent model."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.customer = Customer.objects.create(
            name='Test Customer',
            email='customer@example.com',
            phone_number='+260978123456',
        )
        self.user = User.objects.create_user(
            username='testuser',
            email='user@example.com',
            password='testpass123'
        )
        self.shipment = Shipment.objects.create(
            customer=self.customer,
            sender_name='John Doe',
            sender_phone='+260978111111',
            recipient_name='Jane Doe',
            recipient_phone='+260978222222',
            origin='Lusaka',
            destination='Kitwe',
            description='Electronics',
            quantity=5,
            weight_kg=10.5,
            created_by=self.user,
        )
    
    def test_event_creation(self):
        """Test creating a shipment event."""
        event = ShipmentEvent.objects.create(
            shipment=self.shipment,
            event_type='status_change',
            previous_status='PENDING',
            new_status='CONFIRMED',
            created_by=self.user,
        )
        self.assertEqual(event.event_type, 'status_change')
        self.assertEqual(event.previous_status, 'PENDING')
    
    def test_event_id_is_uuid(self):
        """Test that event ID is UUID."""
        event = ShipmentEvent.objects.create(
            shipment=self.shipment,
            event_type='note_added',
            notes='Test note',
            created_by=self.user,
        )
        self.assertIsNotNone(event.id)
        self.assertEqual(len(str(event.id)), 36)
    
    def test_cascading_delete_on_shipment_delete(self):
        """Test that events are deleted when shipment is deleted."""
        ShipmentEvent.objects.create(
            shipment=self.shipment,
            event_type='note_added',
            notes='Test note',
            created_by=self.user,
        )
        shipment_id = self.shipment.id
        self.assertEqual(ShipmentEvent.objects.filter(shipment_id=shipment_id).count(), 1)
        self.shipment.delete()
        self.assertEqual(ShipmentEvent.objects.filter(shipment_id=shipment_id).count(), 0)
    
    def test_event_ordering(self):
        """Test events are ordered by timestamp descending in model Meta."""
        event1 = ShipmentEvent.objects.create(
            shipment=self.shipment,
            event_type='status_change',
            previous_status='PENDING',
            new_status='CONFIRMED',
            created_by=self.user,
        )
        event2 = ShipmentEvent.objects.create(
            shipment=self.shipment,
            event_type='status_change',
            previous_status='CONFIRMED',
            new_status='PICKED_UP',
            created_by=self.user,
        )
        # The Meta ordering should put most recent (highest timestamp) first
        events = ShipmentEvent.objects.all()[:2]
        # First event should be the one created second
        self.assertGreaterEqual(events[0].timestamp, events[1].timestamp)
    
    def test_event_string_representation(self):
        """Test event __str__ method."""
        event = ShipmentEvent.objects.create(
            shipment=self.shipment,
            event_type='status_change',
            previous_status='PENDING',
            new_status='CONFIRMED',
            created_by=self.user,
        )
        self.assertIn(self.shipment.tracking_reference, str(event))
        self.assertIn('PENDING', str(event))
        self.assertIn('CONFIRMED', str(event))


class ShipmentSerializerTests(TestCase):
    """Tests for Shipment serializer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.customer = Customer.objects.create(
            name='Test Customer',
            email='customer@example.com',
            phone_number='+260978123456',
        )
        self.user = User.objects.create_user(
            username='testuser',
            email='user@example.com',
            password='testpass123'
        )
        self.shipment_data = {
            'customer_id': self.customer.id,
            'sender_name': 'John Doe',
            'sender_phone': '+260978111111',
            'recipient_name': 'Jane Doe',
            'recipient_phone': '+260978222222',
            'origin': 'Lusaka',
            'destination': 'Kitwe',
            'description': 'Electronics',
            'quantity': 5,
            'weight_kg': 10.5,
        }
    
    def test_serializer_contains_expected_fields(self):
        """Test serializer contains all expected fields."""
        shipment = Shipment.objects.create(
            **self.shipment_data,
            customer=self.customer,
            created_by=self.user,
        )
        serializer = ShipmentSerializer(shipment)
        data = serializer.data
        expected_fields = [
            'id',
            'tracking_reference',
            'customer',
            'customer_name',
            'sender_name',
            'recipient_name',
            'origin',
            'destination',
            'status',
            'status_display',
            'created_at',
            'updated_at',
        ]
        for field in expected_fields:
            self.assertIn(field, data)
    
    def test_serializer_read_only_fields(self):
        """Test that read-only fields cannot be written."""
        shipment = Shipment.objects.create(
            **self.shipment_data,
            customer=self.customer,
            created_by=self.user,
        )
        old_ref = shipment.tracking_reference
        
        serializer = ShipmentSerializer(
            shipment,
            data={
                'sender_name': 'Jane Doe',
                'tracking_reference': 'INVALID-REF',
            },
            partial=True,
            context={'request': type('Request', (), {'user': self.user})()}
        )
        self.assertTrue(serializer.is_valid())
        saved = serializer.save()
        self.assertEqual(saved.tracking_reference, old_ref)  # Should not change
    
    def test_serializer_status_validation(self):
        """Test status field validation."""
        serializer = ShipmentSerializer(
            data={
                'customer': self.customer.id,
                'sender_name': 'John Doe',
                'sender_phone': '+260978111111',
                'recipient_name': 'Jane Doe',
                'recipient_phone': '+260978222222',
                'origin': 'Lusaka',
                'destination': 'Kitwe',
                'description': 'Electronics',
                'quantity': 5,
                'weight_kg': 10.5,
                'status': 'INVALID_STATUS',
            },
            context={'request': type('Request', (), {'user': self.user})()}
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn('status', serializer.errors)
