"""
Tests for Customer models and serializers.
"""
import pytest
from django.test import TestCase
from django.core.exceptions import ValidationError
from .models import Customer
from .serializers import CustomerSerializer


class CustomerModelTests(TestCase):
    """Tests for Customer model."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.customer_data = {
            'name': 'Test Customer',
            'email': 'test@example.com',
            'phone_number': '+260978123456',
            'address': '123 Main St',
            'city': 'Lusaka',
            'district': 'lusaka',
            'province': 'lusaka',
            'is_active': True,
        }
    
    def test_customer_creation(self):
        """Test creating a customer."""
        customer = Customer.objects.create(**self.customer_data)
        self.assertEqual(customer.name, 'Test Customer')
        self.assertEqual(customer.email, 'test@example.com')
        self.assertTrue(customer.is_active)
    
    def test_customer_string_representation(self):
        """Test customer __str__ method."""
        customer = Customer.objects.create(**self.customer_data)
        self.assertEqual(str(customer), 'Test Customer')
    
    def test_customer_id_is_uuid(self):
        """Test that customer ID is UUID."""
        customer = Customer.objects.create(**self.customer_data)
        self.assertIsNotNone(customer.id)
        self.assertEqual(len(str(customer.id)), 36)  # UUID4 string length
    
    def test_email_unique_constraint(self):
        """Test that email is unique."""
        Customer.objects.create(**self.customer_data)
        with self.assertRaises(Exception):  # IntegrityError
            Customer.objects.create(**self.customer_data)
    
    def test_email_optional(self):
        """Test that email is optional."""
        data = self.customer_data.copy()
        data['email'] = None
        customer = Customer.objects.create(**data)
        self.assertIsNone(customer.email)
    
    def test_phone_number_validation(self):
        """Test Zambian phone number validation."""
        # Valid formats should work
        valid_formats = [
            '+260978123456',
            '0978123456',
        ]
        for phone in valid_formats:
            data = self.customer_data.copy()
            data['phone_number'] = phone
            data['email'] = f"test-{phone}@example.com"
            customer = Customer.objects.create(**data)
            self.assertEqual(customer.phone_number, phone)
    
    def test_invalid_phone_number(self):
        """Test invalid phone numbers are rejected."""
        invalid_formats = [
            '1234567890',  # Too short
            '+123456789',   # Wrong country code
        ]
        for phone in invalid_formats:
            data = self.customer_data.copy()
            data['phone_number'] = phone
            data['email'] = f"test-{phone}@example.com"
            with self.assertRaises(ValidationError):
                customer = Customer(**data)
                customer.full_clean()
    
    def test_get_shipment_count(self):
        """Test get_shipment_count method."""
        customer = Customer.objects.create(**self.customer_data)
        self.assertEqual(customer.get_shipment_count(), 0)
        # We'll test with actual shipments in integration tests
    
    def test_timestamps(self):
        """Test that created_at and updated_at are set."""
        customer = Customer.objects.create(**self.customer_data)
        self.assertIsNotNone(customer.created_at)
        self.assertIsNotNone(customer.updated_at)
        # Allow small time differences in microseconds
        self.assertAlmostEqual(
            customer.created_at.timestamp(),
            customer.updated_at.timestamp(),
            delta=1
        )
    
    def test_business_registration_number_unique(self):
        """Test that business_registration_number is unique."""
        data = self.customer_data.copy()
        data['business_registration_number'] = 'BRN123456'
        Customer.objects.create(**data)
        
        data['email'] = 'different@example.com'
        with self.assertRaises(Exception):
            Customer.objects.create(**data)


class CustomerSerializerTests(TestCase):
    """Tests for Customer serializer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.customer_data = {
            'name': 'Test Customer',
            'email': 'test@example.com',
            'phone_number': '+260978123456',
            'address': '123 Main St',
            'city': 'Lusaka',
            'district': 'lusaka',
            'province': 'lusaka',
        }
        self.customer = Customer.objects.create(**self.customer_data)
    
    def test_serializer_contains_expected_fields(self):
        """Test serializer contains all expected fields."""
        serializer = CustomerSerializer(self.customer)
        data = serializer.data
        expected_fields = [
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
        for field in expected_fields:
            self.assertIn(field, data)
    
    def test_serializer_read_only_fields(self):
        """Test that read-only fields cannot be written."""
        serializer = CustomerSerializer(
            self.customer,
            data={
                'name': 'Updated Name',
                'id': 'invalid-id',
                'created_at': '2020-01-01T00:00:00Z',
            },
            partial=True
        )
        self.assertTrue(serializer.is_valid())
        # id and created_at should not be updated
        saved = serializer.save()
        self.assertEqual(saved.name, 'Updated Name')
        self.assertNotEqual(str(saved.id), 'invalid-id')
    
    def test_serializer_validation_duplicate_email(self):
        """Test validation of duplicate email."""
        new_customer = Customer.objects.create(
            name='Another Customer',
            email='other@example.com',
            phone_number='0978765432',
        )
        
        serializer = CustomerSerializer(
            new_customer,
            data={
                'name': 'Another Customer',
                'email': 'test@example.com',  # Duplicate
                'phone_number': '0978765432',
            },
            partial=True
        )
        self.assertFalse(serializer.is_valid())
        self.assertIn('email', serializer.errors)
    
    def test_serializer_shipment_count(self):
        """Test that shipment_count is included in serialization."""
        serializer = CustomerSerializer(self.customer)
        data = serializer.data
        self.assertIn('shipment_count', data)
        self.assertEqual(data['shipment_count'], 0)


class CustomerSerializerDetailTests(TestCase):
    """Additional tests for Customer serializer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.customer = Customer.objects.create(
            name='Test Customer',
            email='test@example.com',
            phone_number='+260978123456',
            address='123 Main St',
            city='Lusaka',
            district='lusaka',
            province='lusaka',
        )
    
    def test_serializer_validate_email_with_empty_string(self):
        """Test email validation with empty string."""
        serializer = CustomerSerializer(
            self.customer,
            data={
                'email': '',
            },
            partial=True
        )
        # Empty string should be treated as no value and allowed
        self.assertTrue(serializer.is_valid())
    
    def test_serializer_validate_phone_number_required(self):
        """Test that phone number is required."""
        from django.core.exceptions import ValidationError
        
        # Create data without phone number to test validation
        serializer = CustomerSerializer(
            data={
                'name': 'New Customer',
                'phone_number': '',
            }
        )
        # This should fail because phone_number is required
        self.assertFalse(serializer.is_valid())
    
    def test_serializer_creation_sets_all_fields(self):
        """Test creating customer through serializer."""
        serializer = CustomerSerializer(
            data={
                'name': 'Created Customer',
                'email': 'created@example.com',
                'phone_number': '+260978888888',
                'address': '456 Side St',
                'city': 'Kitwe',
                'district': 'kitwe',
                'province': 'copperbelt',
            }
        )
        self.assertTrue(serializer.is_valid())
        customer = serializer.save()
        self.assertEqual(customer.name, 'Created Customer')
        self.assertEqual(customer.city, 'Kitwe')
    
    def test_serializer_update_all_fields(self):
        """Test updating all customer fields through serializer."""
        serializer = CustomerSerializer(
            self.customer,
            data={
                'name': 'Updated Customer',
                'phone_number': '0978999999',
                'city': 'Kitwe',
                'is_active': False,
            },
            partial=True
        )
        self.assertTrue(serializer.is_valid())
        updated = serializer.save()
        self.assertEqual(updated.name, 'Updated Customer')
        self.assertEqual(updated.city, 'Kitwe')
        self.assertFalse(updated.is_active)


class CustomerListSerializerTests(TestCase):
    """Tests for Customer list serializer."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.customer = Customer.objects.create(
            name='Test Customer',
            email='test@example.com',
            phone_number='+260978123456',
        )
    
    def test_list_serializer_contains_expected_fields(self):
        """Test list serializer contains appropriate fields."""
        from apps.customers.serializers import CustomerListSerializer
        
        serializer = CustomerListSerializer(self.customer)
        data = serializer.data
        expected_fields = ['id', 'name', 'email', 'phone_number', 'is_active']
        for field in expected_fields:
            self.assertIn(field, data)
    
    def test_list_serializer_excludes_unnecessary_fields(self):
        """Test that list serializer excludes verbose fields."""
        from apps.customers.serializers import CustomerListSerializer
        
        serializer = CustomerListSerializer(self.customer)
        data = serializer.data
        # These should not be in list serializer
        self.assertNotIn('address', data)
        self.assertNotIn('created_at', data)
        self.assertNotIn('shipment_count', data)
