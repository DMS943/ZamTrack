"""
Serializers for authentication and user management.
"""
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .models import UserProfile


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration with password validation and profile creation.
    
    Fields:
        email: User email address (unique)
        password: User password (minimum 8 characters, must be strong)
        password_confirm: Password confirmation (must match password)
        first_name: User's first name
        last_name: User's last name
    
    Returns:
        UserProfile with role=customer by default
    """
    password = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'},
        help_text='Password must be at least 8 characters with uppercase, lowercase, and digits.'
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'},
        help_text='Confirm your password.'
    )
    
    class Meta:
        model = User
        fields = ('email', 'password', 'password_confirm', 'first_name', 'last_name')
        extra_kwargs = {
            'email': {
                'required': True,
                'allow_blank': False,
            },
            'first_name': {
                'required': True,
                'allow_blank': False,
            },
            'last_name': {
                'required': True,
                'allow_blank': False,
            },
        }
    
    def validate_email(self, value):
        """Ensure email is unique."""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError('A user with this email already exists.')
        return value
    
    def validate(self, data):
        """
        Validate that passwords match and meet strength requirements.
        """
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({
                'password_confirm': 'Passwords do not match.'
            })
        
        # Validate password strength using Django's validators
        try:
            validate_password(data['password'], user=None)
        except ValidationError as e:
            raise serializers.ValidationError({
                'password': list(e.messages)
            })
        
        return data
    
    def create(self, validated_data):
        """
        Create user. UserProfile is auto-created by signal with role=customer.
        """
        validated_data.pop('password_confirm')
        
        # Create user with username as email
        user = User.objects.create_user(
            username=validated_data['email'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
        )
        
        # UserProfile is auto-created by signal, no need to create manually
        return user


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom JWT token serializer that includes user role and email in token claims.
    
    Token claims include:
        - user_id: User's primary key
        - email: User's email address
        - role: User's role from UserProfile
        - full_name: User's full name
        - exp: Token expiration time
        - iat: Token issued at time
    """
    
    def get_token(self, user):
        """Add custom claims to token."""
        token = super().get_token(user)
        
        # Add custom claims to access token
        token['user_id'] = user.id
        token['email'] = user.email
        token['full_name'] = user.get_full_name()
        
        # Add role from UserProfile if it exists
        try:
            profile = UserProfile.objects.get(user=user)
            token['role'] = profile.role
        except UserProfile.DoesNotExist:
            token['role'] = 'customer'
        
        return token
    
    def validate(self, attrs):
        """Validate credentials and check if user is active."""
        data = super().validate(attrs)
        
        # Include user role and email in response
        try:
            profile = UserProfile.objects.get(user=self.user)
            data['role'] = profile.role
        except UserProfile.DoesNotExist:
            data['role'] = 'customer'
        
        data['email'] = self.user.email
        data['full_name'] = self.user.get_full_name()
        
        return data


class UserLoginSerializer(serializers.Serializer):
    """
    Serializer for user login that returns JWT tokens.
    
    Fields:
        email: User email address
        password: User password
    
    Returns:
        access: JWT access token (60 minute lifetime)
        refresh: JWT refresh token (7 day lifetime)
        role: User's role
        email: User's email
        full_name: User's full name
    """
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    
    def validate(self, data):
        """Authenticate user and return tokens."""
        from django.contrib.auth import authenticate
        
        user = authenticate(
            request=self.context.get('request'),
            username=data['email'],
            password=data['password']
        )
        
        if not user:
            raise serializers.ValidationError('Invalid email or password.')
        
        # Check if user is active
        if not user.is_active:
            raise serializers.ValidationError('User account is inactive.')
        
        data['user'] = user
        return data


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for user profile information.
    
    Fields:
        id: User's primary key (read-only)
        email: User's email (read-only)
        first_name: User's first name
        last_name: User's last name
        role: User's role
        phone_number: User's phone number
        organization: User's organization
        created_at: Profile creation timestamp (read-only)
        updated_at: Profile last update timestamp (read-only)
    """
    email = serializers.SerializerMethodField()
    first_name = serializers.SerializerMethodField()
    last_name = serializers.SerializerMethodField()
    
    class Meta:
        model = UserProfile
        fields = (
            'id', 'email', 'first_name', 'last_name', 'role',
            'phone_number', 'organization', 'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'email', 'created_at', 'updated_at')
    
    def get_email(self, obj):
        """Get user email from related User object."""
        return obj.user.email if obj.user else None
    
    def get_first_name(self, obj):
        """Get user first name from related User object."""
        return obj.user.first_name if obj.user else None
    
    def get_last_name(self, obj):
        """Get user last name from related User object."""
        return obj.user.last_name if obj.user else None
    
    def get_full_name(self, obj):
        """Get user's full name."""
        if obj.user:
            return obj.user.get_full_name()
        return ''


class ChangePasswordSerializer(serializers.Serializer):
    """
    Serializer for changing user password.
    
    Fields:
        old_password: Current password (write-only)
        new_password: New password (write-only, minimum 8 characters, must be strong)
        new_password_confirm: Password confirmation (must match new_password)
    
    Validates:
        - Old password is correct
        - New passwords match
        - New password meets strength requirements
    """
    old_password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    new_password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    new_password_confirm = serializers.CharField(write_only=True, style={'input_type': 'password'})
    
    def validate_old_password(self, value):
        """Verify old password is correct."""
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('Old password is incorrect.')
        return value
    
    def validate(self, data):
        """
        Validate that new passwords match and meet strength requirements.
        """
        if data['new_password'] != data['new_password_confirm']:
            raise serializers.ValidationError({
                'new_password_confirm': 'New passwords do not match.'
            })
        
        # Validate password strength
        try:
            validate_password(data['new_password'], user=self.context['request'].user)
        except ValidationError as e:
            raise serializers.ValidationError({
                'new_password': list(e.messages)
            })
        
        return data
