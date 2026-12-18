"""
Custom permission classes for role-based access control.
"""
from rest_framework.permissions import BasePermission
from django.contrib.auth.models import User


class IsAdmin(BasePermission):
    """Allow access only to admin users."""
    message = 'Only administrators can access this endpoint.'
    
    def has_permission(self, request, view):
        return request.user and request.user.is_staff


class IsOperationsManager(BasePermission):
    """Allow access to operations managers and admins."""
    message = 'Only operations managers can access this endpoint.'
    
    def has_permission(self, request, view):
        if not request.user:
            return False
        if request.user.is_staff:
            return True
        try:
            return request.user.profile.role == 'operations_manager'
        except:
            return False


class IsDeliveryOperator(BasePermission):
    """Allow access to delivery operators, managers, and admins."""
    message = 'Only delivery operators can access this endpoint.'
    
    def has_permission(self, request, view):
        if not request.user:
            return False
        if request.user.is_staff:
            return True
        try:
            role = request.user.profile.role
            return role in ['operations_manager', 'delivery_operator']
        except:
            return False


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
    """Allow access only to delivery operators viewing their assignments."""
    
    def has_permission(self, request, view):
        if not request.user:
            return False
        if request.user.is_staff:
            return True
        try:
            role = request.user.profile.role
            return role == 'delivery_operator'
        except:
            return False
    
    def has_object_permission(self, request, view, obj):
        # Operators can only view their own deliveries
        if hasattr(obj, 'operator'):
            return request.user == obj.operator or request.user.is_staff
        return False
