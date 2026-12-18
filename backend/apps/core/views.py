"""
Views for authentication and user management.
"""
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth.models import User
from django.contrib.auth import authenticate

from .serializers import (
    UserRegistrationSerializer,
    CustomTokenObtainPairSerializer,
    UserLoginSerializer,
    UserProfileSerializer,
    ChangePasswordSerializer,
)
from .models import UserProfile
from .permissions import IsAdmin


class RegisterView(APIView):
    """
    Register a new user account.
    
    POST /api/auth/register
    
    Request body:
        {
            "email": "user@example.com",
            "password": "SecurePassword123",
            "password_confirm": "SecurePassword123",
            "first_name": "John",
            "last_name": "Doe"
        }
    
    Response (201 Created):
        {
            "message": "User registered successfully",
            "user": {
                "id": 1,
                "email": "user@example.com",
                "first_name": "John",
                "last_name": "Doe",
                "role": "customer"
            }
        }
    
    Status codes:
        201: User created successfully
        400: Invalid data or validation error
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        """Create a new user account."""
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            profile = UserProfile.objects.get(user=user)
            
            return Response(
                {
                    'message': 'User registered successfully',
                    'user': {
                        'id': user.id,
                        'email': user.email,
                        'first_name': user.first_name,
                        'last_name': user.last_name,
                        'role': profile.role,
                    }
                },
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """
    Login endpoint that returns JWT tokens with custom claims.
    
    POST /api/auth/login
    
    Request body:
        {
            "email": "user@example.com",
            "password": "SecurePassword123"
        }
    
    Response (200 OK):
        {
            "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
            "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
            "role": "customer",
            "email": "user@example.com",
            "full_name": "John Doe"
        }
    
    Status codes:
        200: Login successful
        401: Invalid credentials
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        """Authenticate user and return JWT tokens."""
        email = request.data.get('email')
        password = request.data.get('password')
        
        if not email or not password:
            return Response(
                {'error': 'Email and password are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Find user by email (username is set to email)
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response(
                {'error': 'Invalid email or password'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # Authenticate with username (which is the email)
        user = authenticate(request=request, username=email, password=password)
        
        if not user:
            return Response(
                {'error': 'Invalid email or password'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        if not user.is_active:
            return Response(
                {'error': 'User account is inactive'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # Generate tokens
        refresh = RefreshToken.for_user(user)
        access_token = refresh.access_token
        
        # Add custom claims to access token
        access_token['user_id'] = user.id
        access_token['email'] = user.email
        access_token['full_name'] = user.get_full_name()
        
        # Add role from UserProfile
        try:
            profile = UserProfile.objects.get(user=user)
            access_token['role'] = profile.role
            role = profile.role
        except UserProfile.DoesNotExist:
            access_token['role'] = 'customer'
            role = 'customer'
        
        return Response(
            {
                'access': str(access_token),
                'refresh': str(refresh),
                'role': role,
                'email': user.email,
                'full_name': user.get_full_name(),
            },
            status=status.HTTP_200_OK
        )


# Keep the old class name for backward compatibility if needed
CustomTokenObtainPairView = LoginView


class CurrentUserView(APIView):
    """
    Get the current authenticated user's profile information.
    
    GET /api/auth/me
    
    Headers:
        Authorization: Bearer <access_token>
    
    Response (200 OK):
        {
            "id": 1,
            "email": "user@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "role": "customer",
            "phone_number": "+260978123456",
            "organization": "Company Name",
            "created_at": "2024-01-01T12:00:00Z",
            "updated_at": "2024-01-02T12:00:00Z"
        }
    
    Status codes:
        200: Success
        401: Unauthorized
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Retrieve current user's profile."""
        try:
            profile = UserProfile.objects.get(user=request.user)
            serializer = UserProfileSerializer(profile)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except UserProfile.DoesNotExist:
            # Create profile if it doesn't exist
            profile = UserProfile.objects.create(user=request.user, role='customer')
            serializer = UserProfileSerializer(profile)
            return Response(serializer.data, status=status.HTTP_200_OK)


class ChangePasswordView(APIView):
    """
    Allow authenticated users to change their password.
    
    POST /api/auth/password/change
    
    Headers:
        Authorization: Bearer <access_token>
    
    Request body:
        {
            "old_password": "OldPassword123",
            "new_password": "NewPassword456",
            "new_password_confirm": "NewPassword456"
        }
    
    Response (200 OK):
        {
            "message": "Password changed successfully"
        }
    
    Status codes:
        200: Password changed successfully
        400: Invalid data or validation error
        401: Unauthorized
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Change user password."""
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user = request.user
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            
            return Response(
                {'message': 'Password changed successfully'},
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    """
    Logout endpoint (token is handled by SimpleJWT).
    
    POST /api/auth/logout
    
    Headers:
        Authorization: Bearer <access_token>
    
    Request body (optional):
        {
            "refresh": "refresh_token_string"
        }
    
    Response (200 OK):
        {
            "message": "Logout successful"
        }
    
    Status codes:
        200: Logout successful
        401: Unauthorized
    
    Note: Since JWT tokens are stateless, logout is handled on the client side by
    removing the access token. The optional refresh token in the request is for
    future blacklisting implementation.
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Logout user."""
        # With SimpleJWT, logout is typically handled on the client side by removing tokens
        # This endpoint is provided for completeness and future token blacklisting
        return Response(
            {'message': 'Logout successful'},
            status=status.HTTP_200_OK
        )


class UserListView(APIView):
    """
    List all users (admin only).
    
    GET /api/users
    
    Headers:
        Authorization: Bearer <access_token>
    
    Query parameters:
        page: Page number (default: 1)
        page_size: Items per page (default: 20)
        search: Search by email or name
        role: Filter by role
    
    Response (200 OK):
        {
            "count": 10,
            "next": "http://api.example.com/api/users?page=2",
            "previous": null,
            "results": [
                {
                    "id": 1,
                    "email": "user@example.com",
                    "first_name": "John",
                    "last_name": "Doe",
                    "role": "customer"
                }
            ]
        }
    
    Status codes:
        200: Success
        401: Unauthorized
        403: Forbidden (not admin)
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get(self, request):
        """List all users with pagination and filtering."""
        # Get query parameters
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))
        search = request.query_params.get('search', '')
        role_filter = request.query_params.get('role', '')
        
        # Build queryset
        queryset = UserProfile.objects.select_related('user').all()
        
        # Apply search filter
        if search:
            queryset = queryset.filter(
                user__email__icontains=search
            ) | queryset.filter(
                user__first_name__icontains=search
            ) | queryset.filter(
                user__last_name__icontains=search
            )
        
        # Apply role filter
        if role_filter:
            queryset = queryset.filter(role=role_filter)
        
        # Count total
        total_count = queryset.count()
        
        # Apply pagination
        start = (page - 1) * page_size
        end = start + page_size
        users = queryset[start:end]
        
        # Serialize data
        serializer = UserProfileSerializer(users, many=True)
        
        return Response(
            {
                'count': total_count,
                'next': f'/api/users?page={page + 1}&page_size={page_size}' if end < total_count else None,
                'previous': f'/api/users?page={page - 1}&page_size={page_size}' if page > 1 else None,
                'results': serializer.data,
            },
            status=status.HTTP_200_OK
        )


class UserDetailView(APIView):
    """
    Retrieve or update a specific user (admin only).
    
    GET /api/users/{id}
    PUT /api/users/{id}
    
    Headers:
        Authorization: Bearer <access_token>
    
    GET Response (200 OK):
        {
            "id": 1,
            "email": "user@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "role": "customer",
            "phone_number": "+260978123456",
            "organization": "Company Name"
        }
    
    PUT Request body:
        {
            "first_name": "Jane",
            "last_name": "Smith",
            "role": "operations_manager",
            "phone_number": "+260978654321",
            "organization": "New Company"
        }
    
    PUT Response (200 OK): Updated user data
    
    Status codes:
        200: Success (GET/PUT)
        204: No content (PUT, if no response body)
        401: Unauthorized
        403: Forbidden (not admin)
        404: User not found
    """
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def get(self, request, user_id):
        """Retrieve user details."""
        try:
            profile = UserProfile.objects.get(id=user_id)
            serializer = UserProfileSerializer(profile)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except UserProfile.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    def put(self, request, user_id):
        """Update user details."""
        try:
            profile = UserProfile.objects.get(id=user_id)
        except UserProfile.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Update user fields
        if 'first_name' in request.data:
            profile.user.first_name = request.data['first_name']
        if 'last_name' in request.data:
            profile.user.last_name = request.data['last_name']
        profile.user.save()
        
        # Update profile fields
        serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
