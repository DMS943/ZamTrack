"""
Tests for Delivery models, serializers, and viewsets.
"""
import base64
import json
import pytest
from datetime import timedelta
from django.test import TestCase, override_settings
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from apps.customers.models import Customer
from apps.shipments.models import Shipment
from apps.core.models import UserProfile, AuditLog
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
        import time
        assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment,
            operator=self.operator,
        )
        # Give a small delay to ensure some time has passed
        time.sleep(0.01)
        elapsed = assignment.get_elapsed_time()
        self.assertGreaterEqual(elapsed.total_seconds(), 0)
    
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
    
    def test_serializer_read_only_fields(self):
        """Test that read-only fields cannot be written."""
        old_timestamp = self.pod.timestamp
        
        serializer = ProofOfDeliverySerializer(
            self.pod,
            data={
                'delivery_notes': 'Updated notes',
                'timestamp': '2020-01-01T00:00:00Z',
            },
            partial=True
        )
        self.assertTrue(serializer.is_valid())
        saved = serializer.save()
        self.assertEqual(saved.timestamp, old_timestamp)
    
    def test_serializer_signature_data_validation(self):
        """Test that signature_data must be valid base64."""
        valid_base64 = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=='
        
        # Test with valid base64 - just test the validation method itself
        serializer = ProofOfDeliverySerializer()
        # This should not raise
        result = serializer.validate_signature_data(valid_base64)
        self.assertEqual(result, valid_base64)
        
        # Test with invalid base64
        with self.assertRaises(Exception):
            serializer.validate_signature_data('not_valid_base64!!!')


class UserSerializerTests(TestCase):
    """Tests for User serializer in deliveries app."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.user = User.objects.create_user(
            username='testuser5',
            first_name='Test',
            last_name='User',
            email='testuser5@example.com',
            password='testpass123'
        )
    
    def test_user_serializer_contains_expected_fields(self):
        """Test that user serializer contains expected fields."""
        from apps.deliveries.serializers import UserSerializer
        
        serializer = UserSerializer(self.user)
        data = serializer.data
        self.assertIn('id', data)
        self.assertIn('username', data)
        self.assertIn('first_name', data)
        self.assertIn('last_name', data)
        self.assertIn('email', data)
    
    def test_user_serializer_read_only_id(self):
        """Test that user id is read-only."""
        from apps.deliveries.serializers import UserSerializer
        
        serializer = UserSerializer(
            self.user,
            data={
                'id': 999,
                'username': 'newname'
            },
            partial=True
        )
        self.assertTrue(serializer.is_valid())
        saved = serializer.save()
        self.assertEqual(saved.id, self.user.id)


class DeliveryAdminTests(TestCase):
    """Tests for Delivery admin display and actions."""
    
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
        self.operator = User.objects.create_user(
            username='adminoperator',
            first_name='Admin',
            last_name='Operator',
            email='adminoperator@example.com',
            password='testpass123'
        )
        UserProfile.objects.get_or_create(user=self.operator, defaults={'role': 'delivery_operator'})
        
        self.shipment = Shipment.objects.create(
            customer=self.customer,
            sender_name='Admin Sender',
            sender_phone='+260978111111',
            recipient_name='Admin Recipient',
            recipient_phone='+260978222222',
            origin='Lusaka',
            destination='Kitwe',
            description='Test Item',
            quantity=1,
            weight_kg=5.0,
            created_by=self.user,
        )
        self.assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment,
            operator=self.operator,
        )
    
    def test_delivery_assignment_string_representation(self):
        """Test DeliveryAssignment __str__ includes tracking ref."""
        assignment_str = str(self.assignment)
        self.assertIn(self.shipment.tracking_reference, assignment_str)
    
    def test_delivery_status_transitions_in_admin(self):
        """Test that delivery status can transition through valid states."""
        # Initial state should be ASSIGNED
        self.assertEqual(self.assignment.status, 'ASSIGNED')
        
        # Transition to IN_PROGRESS
        self.assignment.status = 'IN_PROGRESS'
        self.assignment.save()
        
        # Verify the change persisted
        refreshed = DeliveryAssignment.objects.get(id=self.assignment.id)
        self.assertEqual(refreshed.status, 'IN_PROGRESS')
    
    def test_proof_of_delivery_admin_fields(self):
        """Test that POD has expected admin fields."""
        pod = ProofOfDelivery.objects.create(
            shipment=self.shipment,
            delivery_assignment=self.assignment,
            delivered_by=self.operator,
            recipient_name='Signed Recipient',
            delivery_notes='Delivered successfully to gate'
        )
        
        # Test string representation includes key data
        pod_str = str(pod)
        self.assertIn('POD', pod_str)
        self.assertIn(self.shipment.tracking_reference, pod_str)
    
    def test_delivery_assignment_complete_method(self):
        """Test that complete method updates shipment status."""
        self.assertEqual(self.assignment.status, 'ASSIGNED')
        self.assertEqual(self.shipment.status, 'PENDING')
        
        self.assignment.complete()
        
        # Refresh from DB
        self.assignment.refresh_from_db()
        self.shipment.refresh_from_db()
        
        self.assertEqual(self.assignment.status, 'COMPLETED')
        self.assertEqual(self.shipment.status, 'DELIVERED')
        self.assertIsNotNone(self.shipment.actual_delivery_date)
    
    def test_delivery_assignment_fail_method(self):
        """Test that fail method updates shipment status."""
        self.assignment.fail('Not available')
        
        self.assignment.refresh_from_db()
        self.shipment.refresh_from_db()
        
        self.assertEqual(self.assignment.status, 'FAILED')
        self.assertEqual(self.shipment.status, 'DELAYED')


class DeliveryDetailSerializerTests(TestCase):
    """Tests for DeliveryAssignmentDetailSerializer."""
    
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
            first_name='John',
            last_name='Operator',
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
        self.assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment,
            operator=self.operator,
        )
    
    def test_detail_serializer_includes_proof_of_delivery(self):
        """Test that detail serializer includes POD."""
        from apps.deliveries.serializers import DeliveryAssignmentDetailSerializer
        
        serializer = DeliveryAssignmentDetailSerializer(self.assignment)
        data = serializer.data
        
        self.assertIn('proof_of_delivery', data)
        # POD should be None initially
        self.assertIsNone(data['proof_of_delivery'])


class DeliveryProofSerializerTests(TestCase):
    """Additional tests for ProofOfDelivery serialization."""
    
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
            first_name='John',
            last_name='Operator',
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
    
    def test_serializer_includes_operator_full_name(self):
        """Test that serializer includes operator full name."""
        serializer = ProofOfDeliverySerializer(self.pod)
        data = serializer.data
        
        self.assertIn('operator_name', data)
        self.assertEqual(data['operator_name'], 'John Operator')
    
    def test_serializer_includes_delivered_by_user(self):
        """Test that serializer includes who delivered."""
        serializer = ProofOfDeliverySerializer(self.pod)
        data = serializer.data
        
        self.assertIn('delivered_by_user', data)
        self.assertEqual(data['delivered_by_user'], 'John Operator')


# ============================================================================
# API VIEWSET TESTS - DELIVERY ASSIGNMENT ENDPOINTS
# ============================================================================

@override_settings(DEBUG=False)
class DeliverySimpleAPITests(TestCase):
    """Simple API tests for core delivery endpoints."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.client = APIClient()
        
        # Create manager
        self.manager = User.objects.create_user(
            username='manager',
            first_name='Manager',
            last_name='User',
            email='manager@example.com',
            password='managerpass123'
        )
        UserProfile.objects.create(user=self.manager, role='operations_manager')
        
        # Create operator
        self.operator = User.objects.create_user(
            username='operator',
            first_name='Operator',
            last_name='One',
            email='operator@example.com',
            password='operatorpass123'
        )
        UserProfile.objects.create(user=self.operator, role='delivery_operator')
        
        # Create customer
        self.customer = Customer.objects.create(
            name='Test Customer',
            email='customer@example.com',
            phone_number='+260978123456',
        )
        
        # Create user
        self.user = User.objects.create_user(
            username='user',
            email='user@example.com',
            password='userpass123'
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
            created_by=self.user,
        )
    
    def test_unauthenticated_list_returns_401(self):
        """Test that unauthenticated list request returns 401."""
        response = self.client.get('/api/deliveries/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_manager_can_create_assignment(self):
        """Test that manager can create delivery assignment."""
        self.client.force_authenticate(user=self.manager)
        data = {
            'shipment': self.shipment.id,
            'operator': self.operator.id,
            'notes': 'Test assignment'
        }
        response = self.client.post('/api/deliveries/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['status'], 'ASSIGNED')
    
    def test_operator_cannot_create_assignment(self):
        """Test that operator cannot create assignment."""
        self.client.force_authenticate(user=self.operator)
        data = {
            'shipment': self.shipment.id,
            'operator': self.operator.id,
        }
        response = self.client.post('/api/deliveries/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


@override_settings(DEBUG=False)
class DeliveryAssignmentAPITestSetup(APITestCase):
    """Base setup for delivery assignment API tests."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create admin user
        self.admin = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )
        UserProfile.objects.get_or_create(user=self.admin, defaults={'role': 'admin'})
        
        # Create operations manager
        self.manager = User.objects.create_user(
            username='manager',
            first_name='Manager',
            last_name='User',
            email='manager@example.com',
            password='managerpass123'
        )
        UserProfile.objects.get_or_create(user=self.manager, defaults={'role': 'operations_manager'})
        
        # Create delivery operators
        self.operator1 = User.objects.create_user(
            username='operator1',
            first_name='Operator',
            last_name='One',
            email='operator1@example.com',
            password='operatorpass123'
        )
        UserProfile.objects.get_or_create(user=self.operator1, defaults={'role': 'delivery_operator'})
        
        self.operator2 = User.objects.create_user(
            username='operator2',
            first_name='Operator',
            last_name='Two',
            email='operator2@example.com',
            password='operatorpass123'
        )
        UserProfile.objects.get_or_create(user=self.operator2, defaults={'role': 'delivery_operator'})
        
        # Create customer
        self.customer = Customer.objects.create(
            name='Test Customer',
            email='customer@example.com',
            phone_number='+260978123456',
        )
        
        # Create regular user
        self.user = User.objects.create_user(
            username='regular',
            email='regular@example.com',
            password='regularpass123'
        )
        
        # Create shipments
        self.shipment1 = Shipment.objects.create(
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
        
        self.shipment2 = Shipment.objects.create(
            customer=self.customer,
            sender_name='John Doe',
            sender_phone='+260978111111',
            recipient_name='Jane Doe',
            recipient_phone='+260978222222',
            origin='Lusaka',
            destination='Livingstone',
            description='Clothing',
            quantity=3,
            weight_kg=5.0,
            created_by=self.user,
        )
        
        self.shipment3 = Shipment.objects.create(
            customer=self.customer,
            sender_name='John Doe',
            sender_phone='+260978111111',
            recipient_name='Jane Doe',
            recipient_phone='+260978222222',
            origin='Lusaka',
            destination='Ndola',
            description='Books',
            quantity=10,
            weight_kg=20.0,
            created_by=self.user,
        )
        
        self.client = APIClient()


class DeliveryAssignmentListAPITests(DeliveryAssignmentAPITestSetup):
    """Tests for GET /api/deliveries/ (list)."""
    
    def test_list_unauthenticated_401(self):
        """Test that unauthenticated request gets 401."""
        response = self.client.get('/api/deliveries/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_operator_sees_only_own_assignments(self):
        """Test that operators see only their own delivery assignments."""
        # Create assignments
        assignment1 = DeliveryAssignment.objects.create(
            shipment=self.shipment1,
            operator=self.operator1,
        )
        assignment2 = DeliveryAssignment.objects.create(
            shipment=self.shipment2,
            operator=self.operator2,
        )
        
        # Login as operator1
        self.client.force_authenticate(user=self.operator1)
        response = self.client.get('/api/deliveries/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], str(assignment1.id))
    
    def test_manager_sees_all_assignments(self):
        """Test that managers see all delivery assignments."""
        # Create assignments
        DeliveryAssignment.objects.create(shipment=self.shipment1, operator=self.operator1)
        DeliveryAssignment.objects.create(shipment=self.shipment2, operator=self.operator2)
        
        # Login as manager
        self.client.force_authenticate(user=self.manager)
        response = self.client.get('/api/deliveries/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
    
    def test_admin_sees_all_assignments(self):
        """Test that admins see all delivery assignments."""
        # Create assignments
        DeliveryAssignment.objects.create(shipment=self.shipment1, operator=self.operator1)
        DeliveryAssignment.objects.create(shipment=self.shipment2, operator=self.operator2)
        
        # Login as admin
        self.client.force_authenticate(user=self.admin)
        response = self.client.get('/api/deliveries/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)


class DeliveryAssignmentCreateAPITests(DeliveryAssignmentAPITestSetup):
    """Tests for POST /api/deliveries/ (create)."""
    
    def test_create_requires_operations_manager(self):
        """Test that only operations managers can create assignments."""
        data = {
            'shipment': self.shipment1.id,
            'operator': self.operator1.id,
            'notes': 'Test assignment'
        }
        
        # Test as operator (should fail)
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post('/api/deliveries/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_create_as_manager_succeeds(self):
        """Test that operations managers can create assignments."""
        data = {
            'shipment': self.shipment1.id,
            'operator': self.operator1.id,
            'notes': 'Test assignment'
        }
        
        self.client.force_authenticate(user=self.manager)
        response = self.client.post('/api/deliveries/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['status'], 'ASSIGNED')
        self.assertIsNotNone(response.data['assigned_at'])
    
    def test_create_generates_audit_log(self):
        """Test that creating assignment creates audit log."""
        data = {
            'shipment': self.shipment1.id,
            'operator': self.operator1.id,
        }
        
        self.client.force_authenticate(user=self.manager)
        response = self.client.post('/api/deliveries/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Verify audit log was created
        audit_logs = AuditLog.objects.filter(
            entity_type='DeliveryAssignment',
            action='create',
            user=self.manager
        )
        self.assertEqual(audit_logs.count(), 1)
        self.assertEqual(audit_logs.first().changes['operator_id'], self.operator1.id)


class DeliveryAssignmentRetrieveAPITests(DeliveryAssignmentAPITestSetup):
    """Tests for GET /api/deliveries/{id}/ (retrieve)."""
    
    def setUp(self):
        """Set up test fixtures."""
        super().setUp()
        self.assignment1 = DeliveryAssignment.objects.create(
            shipment=self.shipment1,
            operator=self.operator1,
        )
        self.assignment2 = DeliveryAssignment.objects.create(
            shipment=self.shipment2,
            operator=self.operator2,
        )
    
    def test_operator_can_retrieve_own_delivery(self):
        """Test that operators can retrieve their own delivery assignment."""
        self.client.force_authenticate(user=self.operator1)
        response = self.client.get(f'/api/deliveries/{self.assignment1.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], str(self.assignment1.id))
    
    def test_operator_cannot_retrieve_others_delivery(self):
        """Test that operators cannot retrieve other's delivery assignment."""
        self.client.force_authenticate(user=self.operator1)
        response = self.client.get(f'/api/deliveries/{self.assignment2.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_manager_can_retrieve_any_delivery(self):
        """Test that managers can retrieve any delivery assignment."""
        self.client.force_authenticate(user=self.manager)
        response = self.client.get(f'/api/deliveries/{self.assignment2.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], str(self.assignment2.id))
    
    def test_retrieve_returns_full_details(self):
        """Test that retrieve returns DeliveryAssignmentDetailSerializer."""
        self.client.force_authenticate(user=self.manager)
        response = self.client.get(f'/api/deliveries/{self.assignment1.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('proof_of_delivery', response.data)
        self.assertIn('operator_details', response.data)
        self.assertIn('elapsed_time', response.data)


class DeliveryAssignmentUpdateAPITests(DeliveryAssignmentAPITestSetup):
    """Tests for PUT/PATCH /api/deliveries/{id}/ (update)."""
    
    def setUp(self):
        """Set up test fixtures."""
        super().setUp()
        self.assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment1,
            operator=self.operator1,
        )
    
    def test_update_requires_operations_manager(self):
        """Test that only operations managers can update assignments."""
        data = {'notes': 'Updated notes'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.patch(f'/api/deliveries/{self.assignment.id}/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_manager_can_update_notes(self):
        """Test that managers can update assignment notes."""
        data = {'notes': 'Updated notes'}
        
        self.client.force_authenticate(user=self.manager)
        response = self.client.patch(f'/api/deliveries/{self.assignment.id}/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['notes'], 'Updated notes')
        
        # Verify in DB
        self.assignment.refresh_from_db()
        self.assertEqual(self.assignment.notes, 'Updated notes')


class DeliveryAssignmentDeleteAPITests(DeliveryAssignmentAPITestSetup):
    """Tests for DELETE /api/deliveries/{id}/ (delete)."""
    
    def setUp(self):
        """Set up test fixtures."""
        super().setUp()
        self.assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment1,
            operator=self.operator1,
        )
    
    def test_delete_requires_operations_manager(self):
        """Test that only operations managers can delete assignments."""
        self.client.force_authenticate(user=self.operator1)
        response = self.client.delete(f'/api/deliveries/{self.assignment.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_manager_can_delete_assignment(self):
        """Test that managers can delete assignment."""
        assignment_id = self.assignment.id
        
        self.client.force_authenticate(user=self.manager)
        response = self.client.delete(f'/api/deliveries/{assignment_id}/')
        
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(DeliveryAssignment.objects.filter(id=assignment_id).exists())
    
    def test_delete_generates_audit_log(self):
        """Test that deleting assignment creates audit log."""
        assignment_id = self.assignment.id
        
        self.client.force_authenticate(user=self.manager)
        response = self.client.delete(f'/api/deliveries/{assignment_id}/')
        
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        
        # Verify audit log was created
        audit_logs = AuditLog.objects.filter(
            entity_type='DeliveryAssignment',
            entity_id=str(assignment_id),
            action='delete',
            user=self.manager
        )
        self.assertEqual(audit_logs.count(), 1)


class StatusUpdateAPITests(DeliveryAssignmentAPITestSetup):
    """Tests for POST /api/deliveries/{id}/status/ (status update)."""
    
    def setUp(self):
        """Set up test fixtures."""
        super().setUp()
        self.assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment1,
            operator=self.operator1,
        )
    
    def test_valid_transition_assigned_to_in_progress(self):
        """Test valid transition from ASSIGNED to IN_PROGRESS."""
        data = {'status': 'IN_PROGRESS', 'notes': 'Starting delivery'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/status/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'IN_PROGRESS')
        self.assertEqual(response.data['notes'], 'Starting delivery')
        
        # Verify in DB
        self.assignment.refresh_from_db()
        self.assertEqual(self.assignment.status, 'IN_PROGRESS')
    
    def test_valid_transition_in_progress_to_completed(self):
        """Test valid transition from IN_PROGRESS to COMPLETED."""
        self.assignment.status = 'IN_PROGRESS'
        self.assignment.save()
        
        data = {'status': 'COMPLETED', 'notes': 'Delivery complete'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/status/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'COMPLETED')
        self.assertIsNotNone(response.data['completed_at'])
    
    def test_valid_transition_in_progress_to_failed(self):
        """Test valid transition from IN_PROGRESS to FAILED."""
        self.assignment.status = 'IN_PROGRESS'
        self.assignment.save()
        
        data = {'status': 'FAILED', 'notes': 'Recipient not available'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/status/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'FAILED')
    
    def test_invalid_transition_completed_to_anything(self):
        """Test that completed deliveries cannot transition."""
        self.assignment.status = 'COMPLETED'
        self.assignment.completed_at = timezone.now()
        self.assignment.save()
        
        data = {'status': 'IN_PROGRESS'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/status/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Cannot transition', response.data['detail'])
    
    def test_invalid_transition_failed_to_in_progress(self):
        """Test that failed deliveries cannot transition to in progress."""
        self.assignment.status = 'FAILED'
        self.assignment.save()
        
        data = {'status': 'IN_PROGRESS'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/status/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_invalid_status_rejected(self):
        """Test that invalid status is rejected."""
        data = {'status': 'INVALID_STATUS'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/status/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_operator_can_only_update_own_delivery(self):
        """Test that operators can only update their own deliveries."""
        assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment2,
            operator=self.operator2,
        )
        
        data = {'status': 'IN_PROGRESS'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{assignment.id}/status/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_manager_can_update_any_delivery_status(self):
        """Test that managers can update any delivery status."""
        assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment2,
            operator=self.operator2,
        )
        
        data = {'status': 'IN_PROGRESS'}
        
        self.client.force_authenticate(user=self.manager)
        response = self.client.post(f'/api/deliveries/{assignment.id}/status/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_status_change_updates_timestamp(self):
        """Test that status change updates completed_at timestamp."""
        self.assignment.status = 'IN_PROGRESS'
        self.assignment.save()
        
        data = {'status': 'COMPLETED'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/status/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNotNone(response.data['completed_at'])
    
    def test_status_change_updates_shipment_status_to_delivered(self):
        """Test that completing delivery updates shipment status."""
        self.assignment.status = 'IN_PROGRESS'
        self.assignment.save()
        
        data = {'status': 'COMPLETED'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/status/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Check shipment status
        self.shipment1.refresh_from_db()
        self.assertEqual(self.shipment1.status, 'DELIVERED')
        self.assertIsNotNone(self.shipment1.actual_delivery_date)
    
    def test_status_change_updates_shipment_status_to_delayed(self):
        """Test that failing delivery updates shipment status."""
        self.assignment.status = 'IN_PROGRESS'
        self.assignment.save()
        
        data = {'status': 'FAILED', 'notes': 'Recipient unavailable'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/status/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Check shipment status
        self.shipment1.refresh_from_db()
        self.assertEqual(self.shipment1.status, 'DELAYED')
    
    def test_status_change_creates_audit_log(self):
        """Test that status change creates audit log entry."""
        data = {'status': 'IN_PROGRESS', 'notes': 'Starting'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/status/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify audit log was created
        audit_logs = AuditLog.objects.filter(
            entity_type='DeliveryAssignment',
            entity_id=str(self.assignment.id),
            action='status_change',
            user=self.operator1
        )
        self.assertEqual(audit_logs.count(), 1)
        
        log = audit_logs.first()
        self.assertEqual(log.changes['old_status'], 'ASSIGNED')
        self.assertEqual(log.changes['new_status'], 'IN_PROGRESS')
        self.assertEqual(log.changes['notes'], 'Starting')
    
    def test_status_field_required(self):
        """Test that status field is required."""
        data = {'notes': 'Some notes'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/status/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_notes_field_optional(self):
        """Test that notes field is optional."""
        data = {'status': 'IN_PROGRESS'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/status/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class ProofOfDeliveryUploadAPITests(DeliveryAssignmentAPITestSetup):
    """Tests for POST /api/deliveries/{id}/proof/ (proof upload)."""
    
    def setUp(self):
        """Set up test fixtures."""
        super().setUp()
        self.assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment1,
            operator=self.operator1,
        )
        self.valid_base64_signature = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=='
    
    def test_valid_proof_upload_creates_pod(self):
        """Test that valid proof upload creates ProofOfDelivery record."""
        data = {
            'recipient_name': 'John Doe',
            'signature_data': self.valid_base64_signature,
            'delivery_notes': 'Delivered to front desk'
        }
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/proof/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('proof_of_delivery', response.data)
        self.assertEqual(response.data['proof_of_delivery']['recipient_name'], 'John Doe')
    
    def test_valid_proof_upload_sets_delivery_to_completed(self):
        """Test that proof upload sets delivery status to COMPLETED."""
        data = {'recipient_name': 'John Doe'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/proof/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['delivery']['status'], 'COMPLETED')
    
    def test_valid_proof_upload_updates_shipment_to_delivered(self):
        """Test that proof upload updates shipment status to DELIVERED."""
        data = {'recipient_name': 'John Doe'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/proof/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Check shipment
        self.shipment1.refresh_from_db()
        self.assertEqual(self.shipment1.status, 'DELIVERED')
        self.assertIsNotNone(self.shipment1.actual_delivery_date)
    
    def test_recipient_name_required(self):
        """Test that recipient_name is required."""
        data = {'signature_data': self.valid_base64_signature}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/proof/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_signature_data_optional(self):
        """Test that signature_data is optional."""
        data = {'recipient_name': 'John Doe'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/proof/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_signature_data_must_be_valid_base64(self):
        """Test that signature_data must be valid base64."""
        data = {
            'recipient_name': 'John Doe',
            'signature_data': 'not_valid_base64!!!'
        }
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/proof/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_delivery_notes_optional(self):
        """Test that delivery_notes is optional."""
        data = {'recipient_name': 'John Doe'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/proof/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_only_operator_can_upload_own_proof(self):
        """Test that only the assigned operator can upload proof."""
        assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment2,
            operator=self.operator2,
        )
        
        data = {'recipient_name': 'John Doe'}
        
        # Try as operator1 (not assigned)
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{assignment.id}/proof/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_manager_can_upload_any_proof(self):
        """Test that manager can upload proof for any delivery."""
        data = {'recipient_name': 'John Doe'}
        
        self.client.force_authenticate(user=self.manager)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/proof/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_cannot_create_proof_for_completed_delivery(self):
        """Test that cannot create proof for already-completed delivery."""
        self.assignment.status = 'COMPLETED'
        self.assignment.completed_at = timezone.now()
        self.assignment.save()
        
        data = {'recipient_name': 'John Doe'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/proof/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('IN_PROGRESS or ASSIGNED', response.data['detail'])
    
    def test_cannot_create_second_proof(self):
        """Test that cannot create second proof for same delivery."""
        # Create first proof
        ProofOfDelivery.objects.create(
            shipment=self.shipment1,
            delivery_assignment=self.assignment,
            delivered_by=self.operator1,
            recipient_name='First Person',
        )
        
        # Try to create second
        data = {'recipient_name': 'Second Person'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/proof/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('already exists', response.data['detail'])
    
    def test_proof_captures_recipient_name(self):
        """Test that proof captures recipient_name correctly."""
        data = {'recipient_name': 'Jane Smith'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/proof/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Check in DB
        proof = ProofOfDelivery.objects.get(shipment=self.shipment1)
        self.assertEqual(proof.recipient_name, 'Jane Smith')
    
    def test_proof_captures_delivery_notes(self):
        """Test that proof captures delivery_notes correctly."""
        data = {
            'recipient_name': 'John Doe',
            'delivery_notes': 'Left with security guard'
        }
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/proof/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Check in DB
        proof = ProofOfDelivery.objects.get(shipment=self.shipment1)
        self.assertEqual(proof.delivery_notes, 'Left with security guard')
    
    def test_proof_stores_signature_as_base64(self):
        """Test that proof stores signature_data as base64."""
        data = {
            'recipient_name': 'John Doe',
            'signature_data': self.valid_base64_signature
        }
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/proof/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Check in DB
        proof = ProofOfDelivery.objects.get(shipment=self.shipment1)
        self.assertEqual(proof.signature_data, self.valid_base64_signature)
    
    def test_proof_autosets_timestamp(self):
        """Test that proof automatically sets timestamp."""
        data = {'recipient_name': 'John Doe'}
        
        before = timezone.now()
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/proof/', data, format='json')
        
        after = timezone.now()
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Check timestamp
        proof = ProofOfDelivery.objects.get(shipment=self.shipment1)
        self.assertGreaterEqual(proof.timestamp, before)
        self.assertLessEqual(proof.timestamp, after)


class ProofOfDeliveryGetAPITests(DeliveryAssignmentAPITestSetup):
    """Tests for GET /api/deliveries/{id}/proof/ (retrieve proof)."""
    
    def setUp(self):
        """Set up test fixtures."""
        super().setUp()
        self.assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment1,
            operator=self.operator1,
        )
        self.pod = ProofOfDelivery.objects.create(
            shipment=self.shipment1,
            delivery_assignment=self.assignment,
            delivered_by=self.operator1,
            recipient_name='John Recipient',
            delivery_notes='Delivered successfully'
        )
    
    def test_retrieve_proof_for_own_delivery(self):
        """Test retrieving proof for own delivery."""
        self.client.force_authenticate(user=self.operator1)
        response = self.client.get(f'/api/deliveries/{self.assignment.id}/proof/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['recipient_name'], 'John Recipient')
    
    def test_permission_enforcement_on_get_proof(self):
        """Test that other operators cannot retrieve proof."""
        self.client.force_authenticate(user=self.operator2)
        response = self.client.get(f'/api/deliveries/{self.assignment.id}/proof/')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_404_when_no_proof_exists(self):
        """Test 404 when no proof exists for delivery."""
        assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment2,
            operator=self.operator1,
        )
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.get(f'/api/deliveries/{assignment.id}/proof/')
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_full_pod_details_returned(self):
        """Test that full POD details are returned."""
        self.client.force_authenticate(user=self.operator1)
        response = self.client.get(f'/api/deliveries/{self.assignment.id}/proof/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('id', response.data)
        self.assertIn('recipient_name', response.data)
        self.assertIn('delivery_notes', response.data)
        self.assertIn('timestamp', response.data)
        self.assertIn('delivered_by_user', response.data)


class DeliveryFilteringAPITests(DeliveryAssignmentAPITestSetup):
    """Tests for filtering deliveries by status and other fields."""
    
    def setUp(self):
        """Set up test fixtures."""
        super().setUp()
        # Create deliveries with different statuses
        self.assigned = DeliveryAssignment.objects.create(
            shipment=self.shipment1,
            operator=self.operator1,
            status='ASSIGNED'
        )
        
        self.in_progress = DeliveryAssignment.objects.create(
            shipment=self.shipment2,
            operator=self.operator1,
            status='IN_PROGRESS'
        )
        
        self.completed = DeliveryAssignment.objects.create(
            shipment=self.shipment3,
            operator=self.operator1,
            status='COMPLETED',
            completed_at=timezone.now()
        )
    
    def test_filter_by_status_assigned(self):
        """Test filtering by ASSIGNED status."""
        self.client.force_authenticate(user=self.operator1)
        response = self.client.get('/api/deliveries/?status=ASSIGNED')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['status'], 'ASSIGNED')
    
    def test_filter_by_status_in_progress(self):
        """Test filtering by IN_PROGRESS status."""
        self.client.force_authenticate(user=self.operator1)
        response = self.client.get('/api/deliveries/?status=IN_PROGRESS')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['status'], 'IN_PROGRESS')
    
    def test_filter_by_status_completed(self):
        """Test filtering by COMPLETED status."""
        self.client.force_authenticate(user=self.operator1)
        response = self.client.get('/api/deliveries/?status=COMPLETED')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['status'], 'COMPLETED')
    
    def test_filter_by_operator(self):
        """Test filtering by operator."""
        assignment_op2 = DeliveryAssignment.objects.create(
            shipment=Shipment.objects.create(
                customer=self.customer,
                sender_name='Sender',
                sender_phone='+260978111111',
                recipient_name='Recipient',
                recipient_phone='+260978222222',
                origin='Lusaka',
                destination='Kitwe',
                description='Item',
                quantity=1,
                weight_kg=1.0,
                created_by=self.user,
            ),
            operator=self.operator2,
        )
        
        self.client.force_authenticate(user=self.manager)
        response = self.client.get(f'/api/deliveries/?operator={self.operator1.id}')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 3)
    
    def test_filter_by_shipment(self):
        """Test filtering by shipment."""
        self.client.force_authenticate(user=self.manager)
        response = self.client.get(f'/api/deliveries/?shipment={self.shipment1.id}')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['shipment'], self.shipment1.id)
    
    def test_filter_is_completed_true(self):
        """Test filtering with is_completed=true."""
        self.client.force_authenticate(user=self.operator1)
        response = self.client.get('/api/deliveries/?is_completed=true')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['status'], 'COMPLETED')
    
    def test_filter_is_pending_true(self):
        """Test filtering with is_pending=true."""
        self.client.force_authenticate(user=self.operator1)
        response = self.client.get('/api/deliveries/?is_pending=true')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
    
    def test_combined_filters(self):
        """Test that combined filters work correctly."""
        self.client.force_authenticate(user=self.operator1)
        response = self.client.get(f'/api/deliveries/?status=ASSIGNED&operator={self.operator1.id}')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['status'], 'ASSIGNED')


class DeliveryPermissionTests(DeliveryAssignmentAPITestSetup):
    """Tests for permission enforcement."""
    
    def setUp(self):
        """Set up test fixtures."""
        super().setUp()
        self.assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment1,
            operator=self.operator1,
        )
    
    def test_is_operations_manager_enforced_on_create(self):
        """Test that IsOperationsManager is enforced on create."""
        data = {
            'shipment': self.shipment2.id,
            'operator': self.operator2.id,
        }
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post('/api/deliveries/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_is_operations_manager_enforced_on_update(self):
        """Test that IsOperationsManager is enforced on update."""
        data = {'notes': 'Updated'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.patch(f'/api/deliveries/{self.assignment.id}/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_is_operations_manager_enforced_on_delete(self):
        """Test that IsOperationsManager is enforced on delete."""
        self.client.force_authenticate(user=self.operator1)
        response = self.client.delete(f'/api/deliveries/{self.assignment.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_is_authenticated_enforced_on_list(self):
        """Test that IsAuthenticated is enforced on list."""
        response = self.client.get('/api/deliveries/')
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_is_authenticated_enforced_on_retrieve(self):
        """Test that IsAuthenticated is enforced on retrieve."""
        response = self.client.get(f'/api/deliveries/{self.assignment.id}/')
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class DeliveryEdgeCaseTests(DeliveryAssignmentAPITestSetup):
    """Tests for edge cases and boundary conditions."""
    
    def setUp(self):
        """Set up test fixtures."""
        super().setUp()
        self.assignment = DeliveryAssignment.objects.create(
            shipment=self.shipment1,
            operator=self.operator1,
        )
    
    def test_cannot_transition_from_terminal_states(self):
        """Test that cannot transition from terminal states."""
        # Complete the delivery
        self.assignment.status = 'COMPLETED'
        self.assignment.completed_at = timezone.now()
        self.assignment.save()
        
        # Try to transition
        data = {'status': 'FAILED'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/status/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_completed_delivery_cannot_accept_new_proof(self):
        """Test that completed delivery cannot accept new proof."""
        self.assignment.status = 'COMPLETED'
        self.assignment.completed_at = timezone.now()
        self.assignment.save()
        
        data = {'recipient_name': 'John Doe'}
        
        self.client.force_authenticate(user=self.operator1)
        response = self.client.post(f'/api/deliveries/{self.assignment.id}/proof/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class DeliveryIntegrationTests(DeliveryAssignmentAPITestSetup):
    """Integration tests for complete delivery workflow."""
    
    def setUp(self):
        """Set up test fixtures."""
        super().setUp()
        self.valid_signature = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=='
    
    def test_end_to_end_workflow_create_start_complete(self):
        """Test end-to-end workflow: create → start → complete with proof."""
        # Step 1: Manager creates assignment
        create_data = {
            'shipment': self.shipment1.id,
            'operator': self.operator1.id,
        }
        
        self.client.force_authenticate(user=self.manager)
        create_response = self.client.post('/api/deliveries/', create_data, format='json')
        
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        assignment_id = create_response.data['id']
        self.assertEqual(create_response.data['status'], 'ASSIGNED')
        
        # Step 2: Operator starts delivery
        status_data = {'status': 'IN_PROGRESS', 'notes': 'Delivery started'}
        
        self.client.force_authenticate(user=self.operator1)
        status_response = self.client.post(f'/api/deliveries/{assignment_id}/status/', status_data, format='json')
        
        self.assertEqual(status_response.status_code, status.HTTP_200_OK)
        self.assertEqual(status_response.data['status'], 'IN_PROGRESS')
        
        # Step 3: Operator uploads proof of delivery
        proof_data = {
            'recipient_name': 'Jane Doe',
            'signature_data': self.valid_signature,
            'delivery_notes': 'Delivered successfully'
        }
        
        proof_response = self.client.post(f'/api/deliveries/{assignment_id}/proof/', proof_data, format='json')
        
        self.assertEqual(proof_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(proof_response.data['delivery']['status'], 'COMPLETED')
        
        # Verify shipment is marked DELIVERED
        self.shipment1.refresh_from_db()
        self.assertEqual(self.shipment1.status, 'DELIVERED')
    
    def test_multiple_operators_dont_see_each_other_deliveries(self):
        """Test that multiple operators don't see each other's deliveries."""
        # Create assignments for different operators
        assignment1 = DeliveryAssignment.objects.create(
            shipment=self.shipment1,
            operator=self.operator1,
        )
        assignment2 = DeliveryAssignment.objects.create(
            shipment=self.shipment2,
            operator=self.operator2,
        )
        
        # Operator1 lists deliveries
        self.client.force_authenticate(user=self.operator1)
        response1 = self.client.get('/api/deliveries/')
        
        # Operator1 should see only their own
        self.assertEqual(len(response1.data), 1)
        self.assertEqual(response1.data[0]['id'], str(assignment1.id))
        
        # Try to retrieve operator2's delivery
        response2 = self.client.get(f'/api/deliveries/{assignment2.id}/')
        self.assertEqual(response2.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_manager_oversight_works_correctly(self):
        """Test that manager can see all deliveries and manage them."""
        # Create assignments for different operators
        assignment1 = DeliveryAssignment.objects.create(
            shipment=self.shipment1,
            operator=self.operator1,
        )
        assignment2 = DeliveryAssignment.objects.create(
            shipment=self.shipment2,
            operator=self.operator2,
        )
        
        # Manager lists deliveries
        self.client.force_authenticate(user=self.manager)
        response = self.client.get('/api/deliveries/')
        
        # Manager should see all
        self.assertEqual(len(response.data), 2)
        
        # Manager can retrieve any delivery
        response1 = self.client.get(f'/api/deliveries/{assignment1.id}/')
        response2 = self.client.get(f'/api/deliveries/{assignment2.id}/')
        
        self.assertEqual(response1.status_code, status.HTTP_200_OK)
        self.assertEqual(response2.status_code, status.HTTP_200_OK)
        
        # Manager can update any delivery
        update_response = self.client.patch(
            f'/api/deliveries/{assignment1.id}/',
            {'notes': 'Manager note'},
            format='json'
        )
        self.assertEqual(update_response.status_code, status.HTTP_200_OK)


class DeliveryPerformanceTests(DeliveryAssignmentAPITestSetup):
    """Tests for performance and optimization."""
    
    def test_list_with_many_deliveries_efficient(self):
        """Test that list is efficient with many deliveries (no N+1 queries)."""
        # Create multiple assignments
        for i in range(50):
            shipment = Shipment.objects.create(
                customer=self.customer,
                sender_name=f'Sender {i}',
                sender_phone='+260978111111',
                recipient_name=f'Recipient {i}',
                recipient_phone='+260978222222',
                origin='Lusaka',
                destination=f'Destination {i}',
                description=f'Item {i}',
                quantity=1,
                weight_kg=1.0,
                created_by=self.user,
            )
            DeliveryAssignment.objects.create(
                shipment=shipment,
                operator=self.operator1,
            )
        
        self.client.force_authenticate(user=self.manager)
        
        # Count queries
        from django.test.utils import override_settings
        from django.db import connection, reset_queries
        
        with override_settings(DEBUG=True):
            reset_queries()
            response = self.client.get('/api/deliveries/')
            query_count = len(connection.queries)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Should have minimal queries (not N+1)
        self.assertLess(query_count, 10)

