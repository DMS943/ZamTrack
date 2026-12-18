"""
Tests for Delivery models and serializers.
"""
import base64
import pytest
from django.test import TestCase
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone
from apps.customers.models import Customer
from apps.shipments.models import Shipment
from apps.core.models import UserProfile
from .models import DeliveryAssignment, ProofOfDelivery
from .serializers import DeliveryAssignmentSerializer, ProofOfDeliverySerializer


class DeliveryAssignmentModelTests(TestCase):
    """Tests for DeliveryAssignment model."""
    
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
        self.operator = User.objects.create_user(
            username='operator',
            email='operator@example.com',
            password='testpass123'
        )
        UserProfile.objects.get_or_create(user=self.operator, defaults={'role': 'delivery_operator'})
        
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
    
    def test_delivery_assignment_creation(self):
        """Test creating a delivery assignment."""
        assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment,
            operator=self.operator,
        )
        self.assertEqual(assignment.status, 'ASSIGNED')
        self.assertIsNotNone(assignment.assigned_at)
    
    def test_delivery_assignment_id_is_uuid(self):
        """Test that assignment ID is UUID."""
        assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment,
            operator=self.operator,
        )
        self.assertIsNotNone(assignment.id)
        self.assertEqual(len(str(assignment.id)), 36)
    
    def test_one_assignment_per_shipment(self):
        """Test that there can only be one assignment per shipment."""
        DeliveryAssignment.objects.create(
            shipment=self.shipment,
            operator=self.operator,
        )
        with self.assertRaises(Exception):  # IntegrityError
            DeliveryAssignment.objects.create(
                shipment=self.shipment,
                operator=self.operator,
            )
    
    def test_complete_delivery(self):
        """Test completing a delivery."""
        assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment,
            operator=self.operator,
        )
        assignment.complete('Delivery successful')
        
        self.assertEqual(assignment.status, 'COMPLETED')
        self.assertIsNotNone(assignment.completed_at)
        self.assertEqual(self.shipment.status, 'DELIVERED')
        self.assertIsNotNone(self.shipment.actual_delivery_date)
    
    def test_cannot_complete_already_completed(self):
        """Test that completed deliveries cannot be completed again."""
        assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment,
            operator=self.operator,
        )
        assignment.complete()
        
        with self.assertRaises(ValidationError):
            assignment.complete()
    
    def test_fail_delivery(self):
        """Test failing a delivery."""
        assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment,
            operator=self.operator,
        )
        assignment.fail('Recipient not available')
        
        self.assertEqual(assignment.status, 'FAILED')
        self.assertEqual(self.shipment.status, 'DELAYED')
    
    def test_cannot_fail_completed_delivery(self):
        """Test that completed deliveries cannot be failed."""
        assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment,
            operator=self.operator,
        )
        assignment.complete()
        
        with self.assertRaises(ValidationError):
            assignment.fail()
    
    def test_get_elapsed_time(self):
        """Test calculating elapsed time."""
        assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment,
            operator=self.operator,
        )
        elapsed = assignment.get_elapsed_time()
        self.assertGreater(elapsed.total_seconds(), 0)
    
    def test_string_representation(self):
        """Test assignment __str__ method."""
        assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment,
            operator=self.operator,
        )
        self.assertIn(self.shipment.tracking_reference, str(assignment))


class ProofOfDeliveryModelTests(TestCase):
    """Tests for ProofOfDelivery model."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.customer = Customer.objects.create(
            name='Test Customer 2',
            email='customer2@example.com',
            phone_number='+260978123457',
        )
        self.user = User.objects.create_user(
            username='testuser2',
            email='user2@example.com',
            password='testpass123'
        )
        self.operator = User.objects.create_user(
            username='operator2',
            email='operator2@example.com',
            password='testpass123'
        )
        UserProfile.objects.get_or_create(user=self.operator, defaults={'role': 'delivery_operator'})
        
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
        self.assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment,
            operator=self.operator,
        )
    
    def test_proof_of_delivery_creation(self):
        """Test creating proof of delivery."""
        pod = ProofOfDelivery.objects.create(
            shipment=self.shipment,
            delivery_assignment=self.assignment,
            delivered_by=self.operator,
            recipient_name='John Recipient',
        )
        self.assertEqual(pod.recipient_name, 'John Recipient')
        self.assertIsNotNone(pod.timestamp)
    
    def test_proof_of_delivery_id_is_uuid(self):
        """Test that POD ID is UUID."""
        pod = ProofOfDelivery.objects.create(
            shipment=self.shipment,
            delivery_assignment=self.assignment,
            delivered_by=self.operator,
            recipient_name='John Recipient',
        )
        self.assertIsNotNone(pod.id)
        self.assertEqual(len(str(pod.id)), 36)
    
    def test_one_pod_per_shipment(self):
        """Test that there can only be one POD per shipment."""
        ProofOfDelivery.objects.create(
            shipment=self.shipment,
            delivery_assignment=self.assignment,
            delivered_by=self.operator,
            recipient_name='John Recipient',
        )
        with self.assertRaises(Exception):  # IntegrityError
            ProofOfDelivery.objects.create(
                shipment=self.shipment,
                delivery_assignment=self.assignment,
                delivered_by=self.operator,
                recipient_name='Another Person',
            )
    
    def test_valid_base64_signature(self):
        """Test storing and validating base64 encoded signature."""
        # Create a simple base64 encoded image string
        test_image = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=='
        
        pod = ProofOfDelivery.objects.create(
            shipment=self.shipment,
            delivery_assignment=self.assignment,
            delivered_by=self.operator,
            recipient_name='John Recipient',
            signature_data=test_image,
        )
        self.assertEqual(pod.signature_data, test_image)
    
    def test_invalid_base64_signature(self):
        """Test that invalid base64 is rejected."""
        pod = ProofOfDelivery(
            shipment=self.shipment,
            delivery_assignment=self.assignment,
            delivered_by=self.operator,
            recipient_name='John Recipient',
            signature_data='not valid base64!!!',
        )
        with self.assertRaises(ValidationError):
            pod.clean()
    
    def test_string_representation(self):
        """Test POD __str__ method."""
        pod = ProofOfDelivery.objects.create(
            shipment=self.shipment,
            delivery_assignment=self.assignment,
            delivered_by=self.operator,
            recipient_name='John Recipient',
        )
        self.assertIn('POD', str(pod))
        self.assertIn(self.shipment.tracking_reference, str(pod))
        self.assertIn('John Recipient', str(pod))


class DeliveryAssignmentSerializerTests(TestCase):
    """Tests for DeliveryAssignment serializer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.customer = Customer.objects.create(
            name='Test Customer 3',
            email='customer3@example.com',
            phone_number='+260978123458',
        )
        self.user = User.objects.create_user(
            username='testuser3',
            email='user3@example.com',
            password='testpass123'
        )
        self.operator = User.objects.create_user(
            username='operator3',
            first_name='John',
            last_name='Operator',
            email='operator3@example.com',
            password='testpass123'
        )
        UserProfile.objects.get_or_create(user=self.operator, defaults={'role': 'delivery_operator'})
        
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
        self.assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment,
            operator=self.operator,
        )
    
    def test_serializer_contains_expected_fields(self):
        """Test serializer contains all expected fields."""
        serializer = DeliveryAssignmentSerializer(self.assignment)
        data = serializer.data
        expected_fields = [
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
        for field in expected_fields:
            self.assertIn(field, data)
    
    def test_serializer_read_only_fields(self):
        """Test that read-only fields cannot be written."""
        old_assigned_at = self.assignment.assigned_at
        
        serializer = DeliveryAssignmentSerializer(
            self.assignment,
            data={
                'notes': 'Updated notes',
                'assigned_at': '2020-01-01T00:00:00Z',
            },
            partial=True
        )
        self.assertTrue(serializer.is_valid())
        saved = serializer.save()
        self.assertEqual(saved.assigned_at, old_assigned_at)


class ProofOfDeliverySerializerTests(TestCase):
    """Tests for ProofOfDelivery serializer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.customer = Customer.objects.create(
            name='Test Customer 4',
            email='customer4@example.com',
            phone_number='+260978123459',
        )
        self.user = User.objects.create_user(
            username='testuser4',
            email='user4@example.com',
            password='testpass123'
        )
        self.operator = User.objects.create_user(
            username='operator4',
            first_name='John',
            last_name='Operator',
            email='operator4@example.com',
            password='testpass123'
        )
        UserProfile.objects.get_or_create(user=self.operator, defaults={'role': 'delivery_operator'})
        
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
        self.assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment,
            operator=self.operator,
        )
        self.pod = ProofOfDelivery.objects.create(
            shipment=self.shipment,
            delivery_assignment=self.assignment,
            delivered_by=self.operator,
            recipient_name='John Recipient',
        )
    
    def test_serializer_contains_expected_fields(self):
        """Test serializer contains all expected fields."""
        serializer = ProofOfDeliverySerializer(self.pod)
        data = serializer.data
        expected_fields = [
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
        for field in expected_fields:
            self.assertIn(field, data)
