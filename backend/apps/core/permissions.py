"""
Custom permission classes for role-based access control.
"""
from rest_framework.permissions import BasePermission
from rest_framework.exceptions import PermissionDenied
from django.contrib.auth.models import User


class IsAdmin(BasePermission):
    """
    Allow access only to admin users (staff).
    
    Raises PermissionDenied if user has no profile.
    """
    message = 'Only administrators can access this endpoint.'
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.is_staff


class IsOperationsManager(BasePermission):
    """
    Allow access to operations managers and admins.
    
    Raises PermissionDenied if user has no profile to prevent silent authorization bypasses.
    """
    message = 'Only operations managers can access this endpoint.'
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Staff (admin) always has access
        if request.user.is_staff:
            return True
        
        # Check role from UserProfile
        try:
            profile = request.user.profile
            return profile.role == 'operations_manager'
        except AttributeError:
            # UserProfile doesn't exist - this is a configuration error
            raise PermissionDenied('User profile is missing. Contact administrator.')
        except Exception as e:
            # Unexpected error - log it and fail safely
            import logging
            logger = logging.getLogger(__name__)
            logger.exception(f'Unexpected error in IsOperationsManager permission check: {e}')
            raise PermissionDenied('Permission check failed. Contact administrator.')


class IsDeliveryOperator(BasePermission):
    """
    Allow access to delivery operators, operations managers, and admins.
    
    Raises PermissionDenied if user has no profile to prevent silent authorization bypasses.
    """
    message = 'Only delivery operators can access this endpoint.'
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Staff (admin) always has access
        if request.user.is_staff:
            return True
        
        # Check role from UserProfile
        try:
            profile = request.user.profile
            role = profile.role
            return role in ['operations_manager', 'delivery_operator']
        except AttributeError:
            # UserProfile doesn't exist - this is a configuration error
            raise PermissionDenied('User profile is missing. Contact administrator.')
        except Exception as e:
            # Unexpected error - log it and fail safely
            import logging
            logger = logging.getLogger(__name__)
            logger.exception(f'Unexpected error in IsDeliveryOperator permission check: {e}')
            raise PermissionDenied('Permission check failed. Contact administrator.')


class IsOwnerOrReadOnly(BasePermission):
    """
    Allow access only if user is the owner of the object.
    For customers viewing their own shipments.
    """
    
    def has_object_permission(self, request, view, obj):
        # Allow reading if user is the creator or related to the shipment
        if hasattr(obj, 'customer'):
            # For shipment objects
            return request.user == obj.customer.user or request.user.is_staff
        elif hasattr(obj, 'user'):
            # For other objects
            return request.user == obj.user or request.user.is_staff
        return False


class IsOperator(BasePermission):
    """
    Allow access only to delivery operators viewing their assignments.
    
    Raises PermissionDenied if user has no profile to prevent silent authorization bypasses.
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Staff (admin) always has access
        if request.user.is_staff:
            return True
        
        # Check role from UserProfile
        try:
            profile = request.user.profile
            return profile.role == 'delivery_operator'
        except AttributeError:
            # UserProfile doesn't exist - this is a configuration error
            raise PermissionDenied('User profile is missing. Contact administrator.')
        except Exception as e:
            # Unexpected error - log it and fail safely
            import logging
            logger = logging.getLogger(__name__)
            logger.exception(f'Unexpected error in IsOperator permission check: {e}')
            raise PermissionDenied('Permission check failed. Contact administrator.')
    
    def has_object_permission(self, request, view, obj):
        # Operators can only view their own deliveries
        if hasattr(obj, 'operator'):
            return request.user == obj.operator or request.user.is_staff
        return False
