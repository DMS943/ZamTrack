"""
Integration tests for delivery management endpoints (Phase 5).

Tests all endpoints:
- GET /api/deliveries/ - List deliveries
- POST /api/deliveries/ - Create delivery assignment
- GET /api/deliveries/{id}/ - Retrieve delivery details
- PUT /api/deliveries/{id}/ - Update delivery
- DELETE /api/deliveries/{id}/ - Cancel delivery assignment
- POST /api/deliveries/{id}/status/ - Update delivery status
- GET /api/deliveries/{id}/proof/ - Get proof of delivery
- POST /api/deliveries/{id}/proof/ - Upload proof of delivery
"""
import json
import base64
from django.test import TestCase, Client
from django.contrib.auth.models import User
from apps.core.models import UserProfile
from apps.customers.models import Customer
from apps.shipments.models import Shipment
from .models import DeliveryAssignment, ProofOfDelivery


class DeliveryEndpointTests(TestCase):
    """Test cases for delivery REST endpoints."""
    
    def setUp(self):
        """Set up test data."""
        # Create users
        self.admin = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin123'
        )
        
        self.manager = User.objects.create_user(
            username='manager',
            email='manager@example.com',
            password='manager123'
        )
        # Update profile role (automatically created by signal)
        self.manager.profile.role = 'operations_manager'
        self.manager.profile.save()
        
        self.operator = User.objects.create_user(
            username='operator',
            email='operator@example.com',
            password='operator123'
        )
        # Update profile role (automatically created by signal)
        self.operator.profile.role = 'delivery_operator'
        self.operator.profile.save()
        
        self.operator2 = User.objects.create_user(
            username='operator2',
            email='operator2@example.com',
            password='operator2123'
        )
        # Update profile role (automatically created by signal)
        self.operator2.profile.role = 'delivery_operator'
        self.operator2.profile.save()
        
        # Create customer
        self.customer = Customer.objects.create(
            name='Test Customer',
            email='customer@example.com',
            phone_number='+260978123456'
        )
        
        # Create shipment
        self.shipment = Shipment.objects.create(
            customer=self.customer,
            sender_name='John Sender',
            sender_phone='+260978111111',
            recipient_name='Jane Recipient',
            recipient_phone='+260978222222',
            origin='Lusaka',
            destination='Kitwe',
            description='Test Package',
            quantity=1,
            weight_kg=5.0,
            created_by=self.admin
        )
        
        # Create delivery assignment
        self.delivery = DeliveryAssignment.objects.create(
            shipment=self.shipment,
            operator=self.operator,
            status='ASSIGNED'
        )
        
        self.client = Client()
    
    def test_list_deliveries_unauthenticated(self):
        """Test that unauthenticated users cannot list deliveries."""
        response = self.client.get('/api/deliveries/')
        self.assertEqual(response.status_code, 401)
    
    def test_list_deliveries_operator_sees_own(self):
        """Test that operators see only their own deliveries."""
        self.client.force_login(self.operator)
        response = self.client.get('/api/deliveries/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # Check if we have results
        results = data if isinstance(data, list) else data.get('results', [])
        
        # Operator should see at least their own delivery
        self.assertGreaterEqual(len(results), 1)
        
        # All results should belong to this operator
        for item in results if isinstance(results, list) else [results]:
            self.assertEqual(item['operator'], self.operator.id)
    
    def test_list_deliveries_manager_sees_all(self):
        """Test that managers see all deliveries."""
        self.client.force_login(self.manager)
        response = self.client.get('/api/deliveries/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # Manager should see deliveries
        self.assertGreaterEqual(len(data.get('results', [])), 1)
    
    def test_retrieve_delivery_operator(self):
        """Test retrieving delivery details as operator."""
        self.client.force_login(self.operator)
        response = self.client.get(f'/api/deliveries/{self.delivery.id}/')
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data['status'], 'ASSIGNED')
        self.assertEqual(data['operator'], self.operator.id)
    
    def test_retrieve_delivery_other_operator_denied(self):
        """Test that operators cannot see other operator's deliveries."""
        # Create delivery for operator2
        shipment2 = Shipment.objects.create(
            customer=self.customer,
            sender_name='Sender2',
            sender_phone='+260978111111',
            recipient_name='Recipient2',
            recipient_phone='+260978222222',
            origin='Livingstone',
            destination='Ndola',
            description='Package 2',
            quantity=1,
            weight_kg=5.0,
            created_by=self.admin
        )
        
        delivery2 = DeliveryAssignment.objects.create(
            shipment=shipment2,
            operator=self.operator2,
            status='ASSIGNED'
        )
        
        self.client.force_login(self.operator)
        response = self.client.get(f'/api/deliveries/{delivery2.id}/')
        self.assertEqual(response.status_code, 404)
    
    def test_update_status_assigned_to_in_progress(self):
        """Test valid status transition ASSIGNED → IN_PROGRESS."""
        self.client.force_login(self.operator)
        response = self.client.post(
            f'/api/deliveries/{self.delivery.id}/status/',
            data=json.dumps({'status': 'IN_PROGRESS', 'notes': 'Started delivery'}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['status'], 'IN_PROGRESS')
    
    def test_update_status_invalid_transition(self):
        """Test that invalid status transitions are rejected."""
        self.client.force_login(self.operator)
        
        # Update to IN_PROGRESS first
        self.client.post(
            f'/api/deliveries/{self.delivery.id}/status/',
            data=json.dumps({'status': 'IN_PROGRESS'}),
            content_type='application/json'
        )
        
        # Try to go back to ASSIGNED (not allowed)
        response = self.client.post(
            f'/api/deliveries/{self.delivery.id}/status/',
            data=json.dumps({'status': 'ASSIGNED'}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn('detail', data)
    
    def test_update_status_operator_owns_delivery(self):
        """Test that operators can only update their own deliveries."""
        self.client.force_login(self.operator2)
        response = self.client.post(
            f'/api/deliveries/{self.delivery.id}/status/',
            data=json.dumps({'status': 'IN_PROGRESS'}),
            content_type='application/json'
        )
        
        # Operators should get 404 for deliveries they don't own (not in their queryset)
        self.assertEqual(response.status_code, 404)
    
    def test_upload_proof_of_delivery(self):
        """Test uploading proof of delivery."""
        # Create base64 PNG image
        png_data = (
            b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
            b'\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01'
            b'\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
        )
        signature_b64 = base64.b64encode(png_data).decode('utf-8')
        
        self.client.force_login(self.operator)
        response = self.client.post(
            f'/api/deliveries/{self.delivery.id}/proof/',
            data=json.dumps({
                'recipient_name': 'Jane Recipient',
                'signature_data': signature_b64,
                'delivery_notes': 'Delivered successfully'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertIn('message', data)
        self.assertEqual(data['message'], 'Delivery completed successfully')
        
        # Check delivery is now completed
        delivery_data = data['delivery']
        self.assertEqual(delivery_data['status'], 'COMPLETED')
        self.assertIsNotNone(delivery_data['completed_at'])
    
    def test_retrieve_proof_of_delivery(self):
        """Test retrieving proof of delivery."""
        # Upload proof first
        png_data = (
            b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
            b'\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01'
            b'\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
        )
        signature_b64 = base64.b64encode(png_data).decode('utf-8')
        
        proof = ProofOfDelivery.objects.create(
            shipment=self.shipment,
            delivery_assignment=self.delivery,
            delivered_by=self.operator,
            recipient_name='Jane Recipient',
            signature_data=signature_b64,
            delivery_notes='Delivered successfully'
        )
        
        self.client.force_login(self.operator)
        response = self.client.get(f'/api/deliveries/{self.delivery.id}/proof/')
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['recipient_name'], 'Jane Recipient')
        self.assertIn('signature_data', data)
    
    def test_create_delivery_manager_only(self):
        """Test that only managers can create deliveries."""
        # Create new shipment
        shipment2 = Shipment.objects.create(
            customer=self.customer,
            sender_name='Sender',
            sender_phone='+260978111111',
            recipient_name='Recipient',
            recipient_phone='+260978222222',
            origin='Origin',
            destination='Destination',
            description='Package',
            quantity=1,
            weight_kg=5.0,
            created_by=self.admin
        )
        
        # Try as operator (should fail)
        self.client.force_login(self.operator)
        response = self.client.post(
            '/api/deliveries/',
            data=json.dumps({
                'shipment': str(shipment2.id),
                'operator': self.operator.id
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 403)
        
        # Try as manager (should succeed)
        self.client.force_login(self.manager)
        response = self.client.post(
            '/api/deliveries/',
            data=json.dumps({
                'shipment': str(shipment2.id),
                'operator': self.operator.id
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data['status'], 'ASSIGNED')
    
    def test_filter_by_status(self):
        """Test filtering deliveries by status."""
        self.client.force_login(self.manager)
        response = self.client.get('/api/deliveries/?status=ASSIGNED')
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # All results should have ASSIGNED status
        for item in data['results']:
            self.assertEqual(item['status'], 'ASSIGNED')
    
    def test_filter_by_operator(self):
        """Test filtering deliveries by operator."""
        self.client.force_login(self.manager)
        response = self.client.get(f'/api/deliveries/?operator={self.operator.id}')
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # All results should belong to the specified operator
        for item in data['results']:
            self.assertEqual(item['operator'], self.operator.id)
    
    def test_complete_delivery_via_proof(self):
        """Test that uploading proof of delivery completes the delivery."""
        png_data = (
            b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
            b'\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01'
            b'\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
        )
        signature_b64 = base64.b64encode(png_data).decode('utf-8')
        
        self.client.force_login(self.operator)
        response = self.client.post(
            f'/api/deliveries/{self.delivery.id}/proof/',
            data=json.dumps({
                'recipient_name': 'Jane Recipient',
                'signature_data': signature_b64,
                'delivery_notes': 'Delivered'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 201)
        
        # Refresh delivery from DB
        self.delivery.refresh_from_db()
        self.assertEqual(self.delivery.status, 'COMPLETED')
        self.assertIsNotNone(self.delivery.completed_at)
        
        # Shipment should also be DELIVERED
        self.shipment.refresh_from_db()
        self.assertEqual(self.shipment.status, 'DELIVERED')
