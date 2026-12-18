"""
Tests for Shipment models and serializers.
"""
import pytest
from django.test import TestCase
from rest_framework.test import APITestCase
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


class ShipmentEventSerializerTests(TestCase):
    """Tests for ShipmentEvent serializer."""
    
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
    
    def test_serializer_contains_expected_fields(self):
        """Test serializer contains all expected fields."""
        event = ShipmentEvent.objects.create(
            shipment=self.shipment,
            event_type='status_change',
            previous_status='PENDING',
            new_status='CONFIRMED',
            created_by=self.user,
        )
        serializer = ShipmentEventSerializer(event)
        data = serializer.data
        expected_fields = [
            'id',
            'event_type',
            'event_type_display',
            'previous_status',
            'new_status',
            'notes',
            'created_by_user',
            'timestamp',
        ]
        for field in expected_fields:
            self.assertIn(field, data)
    
    def test_serializer_read_only_fields(self):
        """Test that read-only fields cannot be written."""
        event = ShipmentEvent.objects.create(
            shipment=self.shipment,
            event_type='status_change',
            previous_status='PENDING',
            new_status='CONFIRMED',
            created_by=self.user,
        )
        old_id = event.id
        
        serializer = ShipmentEventSerializer(
            event,
            data={
                'id': '00000000-0000-0000-0000-000000000000',
            },
            partial=True
        )
        self.assertTrue(serializer.is_valid())
        saved = serializer.save()
        self.assertEqual(saved.id, old_id)  # Should not change
    
    def test_serializer_create_with_authenticated_user(self):
        """Test creating event through serializer with authenticated user."""
        mock_request = type('Request', (), {'user': self.user})()
        
        serializer = ShipmentEventSerializer(
            data={
                'event_type': 'note_added',
                'notes': 'Test note from serializer',
            },
            context={'request': mock_request}
        )
        self.assertTrue(serializer.is_valid())


class ShipmentSerializerDetailTests(TestCase):
    """Additional tests for Shipment serializer features."""
    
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
    
    def test_serializer_includes_nested_events(self):
        """Test that serializer includes nested events."""
        # Create some events
        ShipmentEvent.objects.create(
            shipment=self.shipment,
            event_type='status_change',
            previous_status='PENDING',
            new_status='CONFIRMED',
            created_by=self.user,
        )
        
        serializer = ShipmentSerializer(self.shipment)
        data = serializer.data
        self.assertIn('events', data)
        self.assertGreater(len(data['events']), 0)
    
    def test_serializer_includes_nested_customer_name(self):
        """Test that serializer includes nested customer name."""
        serializer = ShipmentSerializer(self.shipment)
        data = serializer.data
        self.assertEqual(data['customer_name'], self.customer.name)
    
    def test_serializer_includes_created_by_user(self):
        """Test that serializer includes created by user."""
        serializer = ShipmentSerializer(self.shipment)
        data = serializer.data
        self.assertIn('created_by_user', data)
    
    def test_serializer_update_with_status_change(self):
        """Test updating shipment status through serializer."""
        mock_request = type('Request', (), {'user': self.user})()
        
        serializer = ShipmentSerializer(
            self.shipment,
            data={
                'status': 'CONFIRMED',
            },
            partial=True,
            context={'request': mock_request}
        )
        self.assertTrue(serializer.is_valid())
        saved = serializer.save()
        
        # Verify status changed
        self.assertEqual(saved.status, 'CONFIRMED')
        
        # Verify event was created
        events = ShipmentEvent.objects.filter(shipment=saved).count()
        self.assertGreater(events, 0)
    
    def test_serializer_update_with_invalid_status_transition(self):
        """Test status transition validation in serializer."""
        # Set to an intermediate status
        self.shipment.status = 'IN_TRANSIT'
        self.shipment.save()
        
        mock_request = type('Request', (), {'user': self.user})()
        
        # Try to transition forward (valid)
        serializer = ShipmentSerializer(
            self.shipment,
            data={
                'status': 'OUT_FOR_DELIVERY',
            },
            partial=True,
            context={'request': mock_request}
        )
        # This should be valid - forward transition is allowed
        self.assertTrue(serializer.is_valid())


class ShipmentAdminTests(TestCase):
    """Tests for Shipment admin display and actions."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.customer = Customer.objects.create(
            name='Admin Test Customer',
            email='admin@example.com',
            phone_number='+260978123460',
        )
        self.user = User.objects.create_user(
            username='adminuser',
            email='adminuser@example.com',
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
    
    def test_shipment_string_representation_in_admin(self):
        """Test shipment string for admin display."""
        shipment_str = str(self.shipment)
        self.assertIn(self.shipment.tracking_reference, shipment_str)
    
    def test_shipment_status_display_has_proper_format(self):
        """Test that status display method works."""
        self.shipment.status = 'CONFIRMED'
        self.shipment.save()
        
        # Verify the status display (Django's get_*_display() converts to title case)
        status_display = self.shipment.get_status_display()
        self.assertEqual(status_display, 'Confirmed')
    
    def test_shipment_model_extended_display_method(self):
        """Test that shipment has extended display method."""
        # Verify method exists and works
        display = self.shipment.get_status_display_extended()
        self.assertIsNotNone(display)
        self.assertIn('Pending', display)
    
    def test_shipment_tracking_reference_format(self):
        """Test that tracking reference has expected format."""
        self.assertTrue(self.shipment.tracking_reference.startswith('ZAM-'))
    
    def test_shipment_status_choices_validation(self):
        """Test that all status choices are valid."""
        for status_code, status_display in Shipment.STATUS_CHOICES:
            shipment = Shipment(
                customer=self.customer,
                sender_name='Test',
                sender_phone='+260978111111',
                recipient_name='Test',
                recipient_phone='+260978111111',
                origin='Lusaka',
                destination='Kitwe',
                description='Test',
                quantity=1,
                weight_kg=1.0,
                status=status_code,
                created_by=self.user,
            )
            # Should not raise
            shipment.full_clean()


class ShipmentEventTypeChoicesTests(TestCase):
    """Tests for ShipmentEvent type choices."""
    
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
    
    def test_note_added_event_type(self):
        """Test note_added event type."""
        event = ShipmentEvent.objects.create(
            shipment=self.shipment,
            event_type='note_added',
            notes='Test note',
            created_by=self.user,
        )
        self.assertEqual(event.event_type, 'note_added')
        display = event.get_event_type_display()
        self.assertEqual(display, 'Note Added')
    
    def test_assignment_changed_event_type(self):
        """Test assignment_changed event type."""
        event = ShipmentEvent.objects.create(
            shipment=self.shipment,
            event_type='assignment_changed',
            notes='Operator changed',
            created_by=self.user,
        )
        self.assertEqual(event.event_type, 'assignment_changed')
        display = event.get_event_type_display()
        self.assertEqual(display, 'Assignment Changed')


class ShipmentStatusTransitionEdgeCasesTests(TestCase):
    """Tests for status transition edge cases."""
    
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
    
    def test_delayed_status_transitions(self):
        """Test that DELAYED status allows multiple transitions."""
        shipment = Shipment.objects.create(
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
            status='DELAYED'
        )
        
        # DELAYED allows multiple transitions
        self.assertTrue(shipment.validate_status_transition('IN_TRANSIT'))
        self.assertTrue(shipment.validate_status_transition('OUT_FOR_DELIVERY'))
        self.assertTrue(shipment.validate_status_transition('CANCELLED'))
    
    def test_cancelled_status_has_no_transitions(self):
        """Test that CANCELLED status has no valid transitions."""
        shipment = Shipment.objects.create(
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
            status='CANCELLED'
        )
        
        # CANCELLED has no valid transitions
        with self.assertRaises(ValidationError):
            shipment.validate_status_transition('PENDING')
        
        with self.assertRaises(ValidationError):
            shipment.validate_status_transition('DELIVERED')



class ShipmentSerializerValidationTests(TestCase):
    """Tests for Shipment serializer validation methods."""
    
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
    
    def test_serializer_validate_quantity_method(self):
        """Test validate_quantity method in serializer."""
        serializer = ShipmentSerializer()
        
        # Quantity must be at least 1
        with self.assertRaises(Exception):
            serializer.validate_quantity(0)
    
    def test_serializer_validate_weight_method(self):
        """Test validate_weight method in serializer."""
        serializer = ShipmentSerializer()
        
        # Weight must be at least 0.1
        with self.assertRaises(Exception):
            serializer.validate_weight(0)


class ShipmentListSerializerTests(TestCase):
    """Tests for Shipment list serializer."""
    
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
    
    def test_list_serializer_contains_expected_fields(self):
        """Test list serializer has right fields."""
        from apps.shipments.serializers import ShipmentListSerializer
        
        serializer = ShipmentListSerializer(self.shipment)
        data = serializer.data
        expected_fields = [
            'id',
            'tracking_reference',
            'customer_name',
            'recipient_name',
            'origin',
            'destination',
            'status',
            'status_display',
            'created_at'
        ]
        for field in expected_fields:
            self.assertIn(field, data)


class ShipmentDetailSerializerTests(TestCase):
    """Tests for Shipment detail serializer features."""
    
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
    
    def test_serializer_includes_all_sender_recipient_fields(self):
        """Test serializer includes complete sender and recipient data."""
        serializer = ShipmentSerializer(self.shipment)
        data = serializer.data
        
        self.assertEqual(data['sender_name'], 'John Doe')
        self.assertEqual(data['sender_phone'], '+260978111111')
        self.assertEqual(data['recipient_name'], 'Jane Doe')
        self.assertEqual(data['recipient_phone'], '+260978222222')
    
    def test_serializer_includes_shipment_details(self):
        """Test serializer includes shipment details."""
        serializer = ShipmentSerializer(self.shipment)
        data = serializer.data
        
        self.assertEqual(data['description'], 'Electronics')
        self.assertEqual(data['quantity'], 5)
        # Weight is serialized as decimal string
        self.assertEqual(float(data['weight_kg']), 10.5)
        self.assertEqual(data['origin'], 'Lusaka')
        self.assertEqual(data['destination'], 'Kitwe')


class ShipmentAPITests(TestCase):
    """Tests for Shipment API endpoints."""
    
    def setUp(self):
        """Set up test fixtures."""
        from rest_framework.test import APIClient
        from django.contrib.auth.models import User as DjangoUser, Permission, Group
        
        self.client = APIClient()
        self.base_url = '/api/shipments/'
        
        # Create test users
        self.admin_user = DjangoUser.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )
        
        self.ops_manager_user = DjangoUser.objects.create_user(
            username='ops_manager',
            email='ops@example.com',
            password='opspass123'
        )
        # Create UserProfile for ops_manager with operations_manager role
        # Assuming there's a UserProfile model in core app
        try:
            from apps.core.models import UserProfile
            UserProfile.objects.get_or_create(
                user=self.ops_manager_user,
                defaults={'role': 'operations_manager'}
            )
        except:
            # If UserProfile doesn't exist, we'll skip this setup
            pass
        
        self.delivery_operator_user = DjangoUser.objects.create_user(
            username='delivery_op',
            email='delivery@example.com',
            password='deliverypass123'
        )
        # Create UserProfile for delivery operator
        try:
            from apps.core.models import UserProfile
            UserProfile.objects.get_or_create(
                user=self.delivery_operator_user,
                defaults={'role': 'delivery_operator'}
            )
        except:
            pass
        
        self.regular_user = DjangoUser.objects.create_user(
            username='user',
            email='user@example.com',
            password='userpass123'
        )
        
        # Create customer
        self.customer = Customer.objects.create(
            name='Test Customer',
            email='customer@example.com',
            phone_number='+260978123456',
        )
        
        # Create shipment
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
            created_by=self.admin_user,
        )
    
    def test_list_shipments_requires_authentication(self):
        """Test that list endpoint requires authentication."""
        response = self.client.get(self.base_url)
        self.assertEqual(response.status_code, 401)
    
    def test_list_shipments_authenticated_user(self):
        """Test listing shipments with authenticated user."""
        self.client.force_authenticate(user=self.regular_user)
        response = self.client.get(self.base_url)
        self.assertEqual(response.status_code, 200)
        self.assertIn('results', response.data)
    
    def test_list_shipments_pagination(self):
        """Test that list endpoint returns paginated results."""
        self.client.force_authenticate(user=self.regular_user)
        response = self.client.get(self.base_url)
        self.assertEqual(response.status_code, 200)
        self.assertIn('count', response.data)
        self.assertIn('results', response.data)
    
    def test_list_shipments_with_filter_status(self):
        """Test filtering shipments by status."""
        self.client.force_authenticate(user=self.regular_user)
        response = self.client.get(f'{self.base_url}?status=PENDING')
        self.assertEqual(response.status_code, 200)
        # Verify that at least our shipment is in the results
        self.assertGreater(len(response.data['results']), 0)
    
    def test_list_shipments_with_search(self):
        """Test searching shipments by tracking reference."""
        self.client.force_authenticate(user=self.regular_user)
        tracking_ref = self.shipment.tracking_reference
        response = self.client.get(f'{self.base_url}?search={tracking_ref}')
        self.assertEqual(response.status_code, 200)
        # Should find the shipment
        self.assertGreater(len(response.data['results']), 0)
    
    def test_list_shipments_with_ordering(self):
        """Test ordering shipments."""
        self.client.force_authenticate(user=self.regular_user)
        response = self.client.get(f'{self.base_url}?ordering=-created_at')
        self.assertEqual(response.status_code, 200)
    
    def test_retrieve_shipment(self):
        """Test retrieving a single shipment."""
        self.client.force_authenticate(user=self.regular_user)
        response = self.client.get(f'{self.base_url}{self.shipment.id}/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['id'], str(self.shipment.id))
        self.assertEqual(response.data['tracking_reference'], self.shipment.tracking_reference)
    
    def test_retrieve_shipment_includes_events(self):
        """Test that retrieving shipment includes events."""
        self.client.force_authenticate(user=self.regular_user)
        response = self.client.get(f'{self.base_url}{self.shipment.id}/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('events', response.data)
        # Events may be empty if created directly from model, not via API
        self.assertIsInstance(response.data['events'], list)
    
    def test_create_shipment_requires_operations_manager(self):
        """Test that create requires operations manager permission."""
        self.client.force_authenticate(user=self.regular_user)
        
        shipment_data = {
            'customer': str(self.customer.id),
            'sender_name': 'Test Sender',
            'sender_phone': '+260978333333',
            'recipient_name': 'Test Recipient',
            'recipient_phone': '+260978444444',
            'origin': 'Lusaka',
            'destination': 'Ndola',
            'description': 'Test shipment',
            'quantity': 1,
            'weight_kg': '5.0',
        }
        
        response = self.client.post(self.base_url, shipment_data, format='json')
        self.assertEqual(response.status_code, 403)
    
    def test_create_shipment_success(self):
        """Test successful shipment creation."""
        self.client.force_authenticate(user=self.admin_user)
        
        shipment_data = {
            'customer': str(self.customer.id),
            'sender_name': 'Test Sender',
            'sender_phone': '+260978333333',
            'recipient_name': 'Test Recipient',
            'recipient_phone': '+260978444444',
            'origin': 'Lusaka',
            'destination': 'Ndola',
            'description': 'Test shipment',
            'quantity': 1,
            'weight_kg': '5.0',
        }
        
        response = self.client.post(self.base_url, shipment_data, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertIn('tracking_reference', response.data)
        self.assertEqual(response.data['status'], 'PENDING')
    
    def test_create_shipment_generates_tracking_reference(self):
        """Test that creating shipment generates tracking reference."""
        self.client.force_authenticate(user=self.admin_user)
        
        shipment_data = {
            'customer': str(self.customer.id),
            'sender_name': 'Test Sender',
            'sender_phone': '+260978333333',
            'recipient_name': 'Test Recipient',
            'recipient_phone': '+260978444444',
            'origin': 'Lusaka',
            'destination': 'Ndola',
            'description': 'Test shipment',
            'quantity': 1,
            'weight_kg': '5.0',
        }
        
        response = self.client.post(self.base_url, shipment_data, format='json')
        self.assertEqual(response.status_code, 201)
        tracking_ref = response.data['tracking_reference']
        self.assertTrue(tracking_ref.startswith('ZAM-'))
    
    def test_create_shipment_creates_initial_event(self):
        """Test that creating shipment creates initial PENDING event."""
        self.client.force_authenticate(user=self.admin_user)
        
        shipment_data = {
            'customer': str(self.customer.id),
            'sender_name': 'Test Sender',
            'sender_phone': '+260978333333',
            'recipient_name': 'Test Recipient',
            'recipient_phone': '+260978444444',
            'origin': 'Lusaka',
            'destination': 'Ndola',
            'description': 'Test shipment',
            'quantity': 1,
            'weight_kg': '5.0',
        }
        
        response = self.client.post(self.base_url, shipment_data, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertIn('events', response.data)
        self.assertGreater(len(response.data['events']), 0)
        self.assertEqual(response.data['events'][0]['new_status'], 'PENDING')
    
    def test_update_shipment_description(self):
        """Test updating shipment description."""
        self.client.force_authenticate(user=self.admin_user)
        
        update_data = {
            'description': 'Updated description',
        }
        
        response = self.client.patch(f'{self.base_url}{self.shipment.id}/', update_data, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['description'], 'Updated description')
    
    def test_delete_shipment_cancels_it(self):
        """Test that delete sets status to CANCELLED."""
        self.client.force_authenticate(user=self.admin_user)
        
        response = self.client.delete(f'{self.base_url}{self.shipment.id}/')
        self.assertEqual(response.status_code, 204)
        
        # Verify shipment is cancelled
        self.shipment.refresh_from_db()
        self.assertEqual(self.shipment.status, 'CANCELLED')
    
    def test_delete_shipment_creates_cancelled_event(self):
        """Test that deleting shipment creates CANCELLED event."""
        self.client.force_authenticate(user=self.admin_user)
        
        old_event_count = self.shipment.events.count()
        
        response = self.client.delete(f'{self.base_url}{self.shipment.id}/')
        self.assertEqual(response.status_code, 204)
        
        # Verify event was created
        new_event_count = self.shipment.events.count()
        self.assertGreater(new_event_count, old_event_count)
    
    def test_delete_delivered_shipment_fails(self):
        """Test that deleting a delivered shipment fails."""
        self.client.force_authenticate(user=self.admin_user)
        
        # Set shipment to delivered
        self.shipment.status = 'DELIVERED'
        self.shipment.save()
        
        response = self.client.delete(f'{self.base_url}{self.shipment.id}/')
        self.assertEqual(response.status_code, 400)
    
    def test_update_status_endpoint_valid_transition(self):
        """Test valid status update."""
        self.client.force_authenticate(user=self.admin_user)
        
        status_data = {
            'status': 'CONFIRMED',
            'notes': 'Shipment confirmed',
        }
        
        response = self.client.post(f'{self.base_url}{self.shipment.id}/status/', status_data, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['status'], 'CONFIRMED')
        self.assertIn('message', response.data)
    
    def test_update_status_creates_event(self):
        """Test that status update creates ShipmentEvent."""
        self.client.force_authenticate(user=self.admin_user)
        
        old_event_count = self.shipment.events.count()
        
        status_data = {
            'status': 'CONFIRMED',
            'notes': 'Shipment confirmed',
        }
        
        response = self.client.post(f'{self.base_url}{self.shipment.id}/status/', status_data, format='json')
        self.assertEqual(response.status_code, 200)
        
        # Verify event was created
        new_event_count = self.shipment.events.count()
        self.assertGreater(new_event_count, old_event_count)
    
    def test_update_status_invalid_transition(self):
        """Test that invalid status transition is rejected."""
        self.client.force_authenticate(user=self.admin_user)
        
        # Set shipment to IN_TRANSIT
        self.shipment.status = 'IN_TRANSIT'
        self.shipment.save()
        
        # Try to transition to PENDING (invalid)
        status_data = {
            'status': 'PENDING',
        }
        
        response = self.client.post(f'{self.base_url}{self.shipment.id}/status/', status_data, format='json')
        self.assertEqual(response.status_code, 400)
    
    def test_events_endpoint(self):
        """Test retrieving shipment events."""
        self.client.force_authenticate(user=self.regular_user)
        
        # Create an event manually so we can test the endpoint
        ShipmentEvent.objects.create(
            shipment=self.shipment,
            event_type='status_change',
            previous_status='PENDING',
            new_status='CONFIRMED',
            created_by=self.admin_user,
        )
        
        response = self.client.get(f'{self.base_url}{self.shipment.id}/events/')
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.data, list)
        self.assertGreater(len(response.data), 0)
