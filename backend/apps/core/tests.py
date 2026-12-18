"""
Tests for authentication and user management.
"""
import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from .models import UserProfile
from .permissions import IsAdmin, IsOperationsManager, IsDeliveryOperator, IsOperator


@pytest.mark.django_db
class TestUserRegistration:
    """Tests for user registration endpoint."""
    
    def setup_method(self):
        """Set up test client."""
        self.client = APIClient()
        self.register_url = '/api/auth/register'
    
    def test_valid_registration(self):
        """Test successful user registration with valid data."""
        data = {
            'email': 'newuser@example.com',
            'password': 'SecurePassword123',
            'password_confirm': 'SecurePassword123',
            'first_name': 'John',
            'last_name': 'Doe',
        }
        
        response = self.client.post(self.register_url, data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['user']['email'] == 'newuser@example.com'
        assert response.data['user']['role'] == 'customer'
        assert User.objects.filter(email='newuser@example.com').exists()
        
        # Check UserProfile was created
        user = User.objects.get(email='newuser@example.com')
        assert UserProfile.objects.filter(user=user).exists()
    
    def test_registration_default_role_customer(self):
        """Test that registered users get customer role by default."""
        data = {
            'email': 'customer@example.com',
            'password': 'SecurePassword123',
            'password_confirm': 'SecurePassword123',
            'first_name': 'Jane',
            'last_name': 'Smith',
        }
        
        response = self.client.post(self.register_url, data)
        
        assert response.status_code == status.HTTP_201_CREATED
        user = User.objects.get(email='customer@example.com')
        profile = UserProfile.objects.get(user=user)
        assert profile.role == 'customer'
    
    def test_registration_userprofile_created(self):
        """Test that UserProfile is auto-created on registration."""
        data = {
            'email': 'profile@example.com',
            'password': 'SecurePassword123',
            'password_confirm': 'SecurePassword123',
            'first_name': 'Test',
            'last_name': 'User',
        }
        
        response = self.client.post(self.register_url, data)
        
        assert response.status_code == status.HTTP_201_CREATED
        user = User.objects.get(email='profile@example.com')
        assert user.profile is not None
        assert user.profile.role == 'customer'
    
    def test_password_mismatch(self):
        """Test registration fails when passwords don't match."""
        data = {
            'email': 'mismatch@example.com',
            'password': 'SecurePassword123',
            'password_confirm': 'DifferentPassword456',
            'first_name': 'John',
            'last_name': 'Doe',
        }
        
        response = self.client.post(self.register_url, data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'password_confirm' in response.data
    
    def test_password_too_short(self):
        """Test registration fails when password is too short."""
        data = {
            'email': 'short@example.com',
            'password': 'short1',
            'password_confirm': 'short1',
            'first_name': 'John',
            'last_name': 'Doe',
        }
        
        response = self.client.post(self.register_url, data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'password' in response.data
    
    def test_weak_password(self):
        """Test registration fails with weak password."""
        data = {
            'email': 'weak@example.com',
            'password': 'password123',  # No uppercase
            'password_confirm': 'password123',
            'first_name': 'John',
            'last_name': 'Doe',
        }
        
        response = self.client.post(self.register_url, data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_duplicate_email(self):
        """Test registration fails with duplicate email."""
        # Create first user
        User.objects.create_user(
            username='existing@example.com',
            email='existing@example.com',
            password='SecurePassword123'
        )
        
        # Try to register with same email
        data = {
            'email': 'existing@example.com',
            'password': 'SecurePassword123',
            'password_confirm': 'SecurePassword123',
            'first_name': 'Jane',
            'last_name': 'Doe',
        }
        
        response = self.client.post(self.register_url, data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'email' in response.data


@pytest.mark.django_db
class TestUserLogin:
    """Tests for user login endpoint."""
    
    def setup_method(self):
        """Set up test client and test user."""
        self.client = APIClient()
        self.login_url = '/api/auth/login'
        
        # Create test user (UserProfile is auto-created by signal)
        self.user = User.objects.create_user(
            username='testuser@example.com',
            email='testuser@example.com',
            password='SecurePassword123'
        )
        self.user.first_name = 'Test'
        self.user.last_name = 'User'
        self.user.save()
        
        # Update profile role (already created by signal)
        self.profile = self.user.profile
        self.profile.role = 'customer'
        self.profile.save()
    
    def test_valid_login(self):
        """Test successful login returns access and refresh tokens."""
        data = {
            'email': 'testuser@example.com',
            'password': 'SecurePassword123'
        }
        
        response = self.client.post(self.login_url, data)
        
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert 'refresh' in response.data
    
    def test_login_returns_user_info(self):
        """Test login response includes user role and email."""
        data = {
            'email': 'testuser@example.com',
            'password': 'SecurePassword123'
        }
        
        response = self.client.post(self.login_url, data)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['email'] == 'testuser@example.com'
        assert response.data['role'] == 'customer'
        assert response.data['full_name'] == 'Test User'
    
    def test_invalid_credentials(self):
        """Test login fails with invalid credentials."""
        data = {
            'email': 'testuser@example.com',
            'password': 'WrongPassword123'
        }
        
        response = self.client.post(self.login_url, data)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_nonexistent_user(self):
        """Test login fails for non-existent user."""
        data = {
            'email': 'nonexistent@example.com',
            'password': 'SomePassword123'
        }
        
        response = self.client.post(self.login_url, data)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_token_contains_role(self):
        """Test that access token contains user role in claims."""
        data = {
            'email': 'testuser@example.com',
            'password': 'SecurePassword123'
        }
        
        response = self.client.post(self.login_url, data)
        
        assert response.status_code == status.HTTP_200_OK
        
        # Decode token to check claims
        access_token = AccessToken(response.data['access'])
        assert access_token['role'] == 'customer'
        assert access_token['email'] == 'testuser@example.com'
    
    def test_token_lifetime(self):
        """Test that tokens have correct lifetime values."""
        data = {
            'email': 'testuser@example.com',
            'password': 'SecurePassword123'
        }
        
        response = self.client.post(self.login_url, data)
        
        assert response.status_code == status.HTTP_200_OK
        
        # Check token lifetime
        access_token = AccessToken(response.data['access'])
        assert 'exp' in access_token
        assert 'iat' in access_token


@pytest.mark.django_db
class TestCurrentUserView:
    """Tests for current user profile endpoint."""
    
    def setup_method(self):
        """Set up test client and authenticated user."""
        self.client = APIClient()
        self.current_user_url = '/api/auth/me'
        
        # Create test user (UserProfile is auto-created by signal)
        self.user = User.objects.create_user(
            username='testuser@example.com',
            email='testuser@example.com',
            password='SecurePassword123'
        )
        self.user.first_name = 'Test'
        self.user.last_name = 'User'
        self.user.save()
        
        # Update profile
        self.profile = self.user.profile
        self.profile.role = 'customer'
        self.profile.phone_number = '+260978123456'
        self.profile.save()
    
    def test_current_user_authenticated(self):
        """Test authenticated user can retrieve own profile."""
        # Create token
        refresh = RefreshToken.for_user(self.user)
        access = str(refresh.access_token)
        
        # Set authorization header
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        
        response = self.client.get(self.current_user_url)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['email'] == 'testuser@example.com'
        assert response.data['first_name'] == 'Test'
        assert response.data['last_name'] == 'User'
        assert response.data['role'] == 'customer'
    
    def test_current_user_unauthenticated(self):
        """Test unauthenticated user cannot access current user endpoint."""
        response = self.client.get(self.current_user_url)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_profile_data_matches(self):
        """Test that returned profile data matches UserProfile."""
        refresh = RefreshToken.for_user(self.user)
        access = str(refresh.access_token)
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        
        response = self.client.get(self.current_user_url)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['phone_number'] == '+260978123456'


@pytest.mark.django_db
class TestChangePassword:
    """Tests for change password endpoint."""
    
    def setup_method(self):
        """Set up test client and test user."""
        self.client = APIClient()
        self.change_password_url = '/api/auth/password/change'
        
        # Create test user (UserProfile is auto-created by signal)
        self.user = User.objects.create_user(
            username='testuser@example.com',
            email='testuser@example.com',
            password='SecurePassword123'
        )
        
        # Update profile role
        self.user.profile.role = 'customer'
        self.user.profile.save()
    
    def test_valid_password_change(self):
        """Test successful password change."""
        refresh = RefreshToken.for_user(self.user)
        access = str(refresh.access_token)
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        
        data = {
            'old_password': 'SecurePassword123',
            'new_password': 'NewSecurePassword456',
            'new_password_confirm': 'NewSecurePassword456'
        }
        
        response = self.client.post(self.change_password_url, data)
        
        assert response.status_code == status.HTTP_200_OK
        
        # Verify new password works
        self.user.refresh_from_db()
        assert self.user.check_password('NewSecurePassword456')
    
    def test_wrong_old_password(self):
        """Test password change fails with wrong old password."""
        refresh = RefreshToken.for_user(self.user)
        access = str(refresh.access_token)
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        
        data = {
            'old_password': 'WrongPassword123',
            'new_password': 'NewSecurePassword456',
            'new_password_confirm': 'NewSecurePassword456'
        }
        
        response = self.client.post(self.change_password_url, data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_new_passwords_dont_match(self):
        """Test password change fails when new passwords don't match."""
        refresh = RefreshToken.for_user(self.user)
        access = str(refresh.access_token)
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        
        data = {
            'old_password': 'SecurePassword123',
            'new_password': 'NewSecurePassword456',
            'new_password_confirm': 'DifferentPassword789'
        }
        
        response = self.client.post(self.change_password_url, data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_weak_new_password(self):
        """Test password change fails with weak new password."""
        refresh = RefreshToken.for_user(self.user)
        access = str(refresh.access_token)
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        
        data = {
            'old_password': 'SecurePassword123',
            'new_password': 'weak123',
            'new_password_confirm': 'weak123'
        }
        
        response = self.client.post(self.change_password_url, data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_unauthenticated_change_password(self):
        """Test unauthenticated user cannot change password."""
        data = {
            'old_password': 'SecurePassword123',
            'new_password': 'NewSecurePassword456',
            'new_password_confirm': 'NewSecurePassword456'
        }
        
        response = self.client.post(self.change_password_url, data)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestUserListView:
    """Tests for user list endpoint."""
    
    def setup_method(self):
        """Set up test client and test users."""
        self.client = APIClient()
        self.user_list_url = '/api/users/'
        
        # Create admin user (UserProfile auto-created by signal)
        self.admin_user = User.objects.create_user(
            username='admin@example.com',
            email='admin@example.com',
            password='SecurePassword123',
            is_staff=True
        )
        self.admin_user.profile.role = 'admin'
        self.admin_user.profile.save()
        
        # Create regular user
        self.regular_user = User.objects.create_user(
            username='user@example.com',
            email='user@example.com',
            password='SecurePassword123'
        )
        self.regular_user.profile.role = 'customer'
        self.regular_user.profile.save()
    
    def test_admin_can_list_users(self):
        """Test admin user can list all users."""
        refresh = RefreshToken.for_user(self.admin_user)
        access = str(refresh.access_token)
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        
        response = self.client.get(self.user_list_url)
        
        assert response.status_code == status.HTTP_200_OK
        assert 'count' in response.data
        assert 'results' in response.data
    
    def test_non_admin_cannot_list_users(self):
        """Test non-admin user cannot list users."""
        refresh = RefreshToken.for_user(self.regular_user)
        access = str(refresh.access_token)
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        
        response = self.client.get(self.user_list_url)
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_unauthenticated_cannot_list_users(self):
        """Test unauthenticated user cannot list users."""
        response = self.client.get(self.user_list_url)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestUserDetailView:
    """Tests for user detail endpoint."""
    
    def setup_method(self):
        """Set up test client and test users."""
        self.client = APIClient()
        
        # Create admin user (UserProfile auto-created by signal)
        self.admin_user = User.objects.create_user(
            username='admin@example.com',
            email='admin@example.com',
            password='SecurePassword123',
            is_staff=True
        )
        self.admin_profile = UserProfile.objects.get(user=self.admin_user)
        self.admin_profile.role = 'admin'
        self.admin_profile.save()
        
        # Create target user
        self.target_user = User.objects.create_user(
            username='target@example.com',
            email='target@example.com',
            password='SecurePassword123'
        )
        self.target_profile = UserProfile.objects.get(user=self.target_user)
        self.target_profile.role = 'customer'
        self.target_profile.save()
        
        self.user_detail_url = f'/api/users/{self.target_profile.id}/'
    
    def test_admin_can_retrieve_user(self):
        """Test admin can retrieve user details."""
        refresh = RefreshToken.for_user(self.admin_user)
        access = str(refresh.access_token)
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        
        response = self.client.get(self.user_detail_url)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['email'] == 'target@example.com'
    
    def test_admin_can_update_user(self):
        """Test admin can update user details."""
        refresh = RefreshToken.for_user(self.admin_user)
        access = str(refresh.access_token)
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        
        data = {
            'first_name': 'Updated',
            'last_name': 'Name',
            'phone_number': '+260978654321'
        }
        
        response = self.client.put(self.user_detail_url, data)
        
        assert response.status_code == status.HTTP_200_OK
        
        # Verify update
        self.target_user.refresh_from_db()
        assert self.target_user.first_name == 'Updated'
    
    def test_non_admin_cannot_retrieve_user(self):
        """Test non-admin cannot access user detail."""
        regular_user = User.objects.create_user(
            username='user@example.com',
            email='user@example.com',
            password='SecurePassword123'
        )
        regular_user.profile.role = 'customer'
        regular_user.profile.save()
        
        refresh = RefreshToken.for_user(regular_user)
        access = str(refresh.access_token)
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        
        response = self.client.get(self.user_detail_url)
        
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestTokenRefresh:
    """Tests for token refresh functionality."""
    
    def setup_method(self):
        """Set up test client and test user."""
        self.client = APIClient()
        self.refresh_url = '/api/auth/token/refresh'
        
        # Create test user (UserProfile auto-created by signal)
        self.user = User.objects.create_user(
            username='testuser@example.com',
            email='testuser@example.com',
            password='SecurePassword123'
        )
        self.user.profile.role = 'customer'
        self.user.profile.save()
    
    def test_refresh_token_valid(self):
        """Test refresh token can be used to get new access token."""
        refresh = RefreshToken.for_user(self.user)
        
        data = {'refresh': str(refresh)}
        
        response = self.client.post(self.refresh_url, data)
        
        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
    
    def test_invalid_refresh_token(self):
        """Test invalid refresh token is rejected."""
        data = {'refresh': 'invalid.token.here'}
        
        response = self.client.post(self.refresh_url, data)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestLogoutView:
    """Tests for logout endpoint."""
    
    def setup_method(self):
        """Set up test client and test user."""
        self.client = APIClient()
        self.logout_url = '/api/auth/logout'
        
        # Create test user (UserProfile auto-created by signal)
        self.user = User.objects.create_user(
            username='testuser@example.com',
            email='testuser@example.com',
            password='SecurePassword123'
        )
        self.user.profile.role = 'customer'
        self.user.profile.save()
    
    def test_logout_requires_authentication(self):
        """Test logout endpoint requires authentication."""
        response = self.client.post(self.logout_url)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_logout_authenticated_user(self):
        """Test authenticated user can logout."""
        refresh = RefreshToken.for_user(self.user)
        access = str(refresh.access_token)
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        
        response = self.client.post(self.logout_url)
        
        assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
class TestPermissionClasses:
    """Tests for custom permission classes."""
    
    def setup_method(self):
        """Set up test users with different roles."""
        # Create admin user (UserProfile auto-created by signal)
        self.admin_user = User.objects.create_user(
            username='admin@example.com',
            email='admin@example.com',
            password='SecurePassword123',
            is_staff=True
        )
        self.admin_user.profile.role = 'admin'
        self.admin_user.profile.save()
        
        # Create operations manager
        self.ops_manager = User.objects.create_user(
            username='ops@example.com',
            email='ops@example.com',
            password='SecurePassword123'
        )
        self.ops_manager.profile.role = 'operations_manager'
        self.ops_manager.profile.save()
        
        # Create delivery operator
        self.operator = User.objects.create_user(
            username='operator@example.com',
            email='operator@example.com',
            password='SecurePassword123'
        )
        self.operator.profile.role = 'delivery_operator'
        self.operator.profile.save()
        
        # Create customer
        self.customer = User.objects.create_user(
            username='customer@example.com',
            email='customer@example.com',
            password='SecurePassword123'
        )
        self.customer.profile.role = 'customer'
        self.customer.profile.save()
    
    def test_is_admin_permission(self):
        """Test IsAdmin permission only allows staff users."""
        perm = IsAdmin()
        
        from unittest.mock import Mock
        
        # Admin should pass
        admin_request = Mock()
        admin_request.user = self.admin_user
        assert perm.has_permission(admin_request, None)
        
        # Non-admin request
        customer_request = Mock()
        customer_request.user = self.customer
        assert not perm.has_permission(customer_request, None)
    
    def test_is_operations_manager_permission(self):
        """Test IsOperationsManager permission."""
        perm = IsOperationsManager()
        
        from unittest.mock import Mock
        
        # Operations manager request
        manager_request = Mock()
        manager_request.user = self.ops_manager
        manager_request.user.profile = self.ops_manager.profile
        assert perm.has_permission(manager_request, None)
        
        # Customer request
        customer_request = Mock()
        customer_request.user = self.customer
        customer_request.user.profile = self.customer.profile
        assert not perm.has_permission(customer_request, None)
    
    def test_is_delivery_operator_permission(self):
        """Test IsDeliveryOperator permission."""
        perm = IsDeliveryOperator()
        
        from unittest.mock import Mock
        
        # Operator request
        operator_request = Mock()
        operator_request.user = self.operator
        operator_request.user.profile = self.operator.profile
        assert perm.has_permission(operator_request, None)
        
        # Customer request
        customer_request = Mock()
        customer_request.user = self.customer
        customer_request.user.profile = self.customer.profile
        assert not perm.has_permission(customer_request, None)
    
    def test_is_operator_permission(self):
        """Test IsOperator permission."""
        perm = IsOperator()
        
        from unittest.mock import Mock
        
        # Operator request
        operator_request = Mock()
        operator_request.user = self.operator
        operator_request.user.profile = self.operator.profile
        assert perm.has_permission(operator_request, None)
        
        # Customer request
        customer_request = Mock()
        customer_request.user = self.customer
        customer_request.user.profile = self.customer.profile
        assert not perm.has_permission(customer_request, None)
