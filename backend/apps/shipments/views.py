"""
Views for Shipment management API.

Implements REST API endpoints for creating, reading, updating, and managing shipments
with filtering, search, pagination, and status update endpoints.
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db import transaction

from apps.core.permissions import IsOperationsManager, IsDeliveryOperator
from .models import Shipment, ShipmentEvent
from .serializers import (
    ShipmentSerializer,
    ShipmentListSerializer,
    ShipmentEventSerializer,
)
from .filters import ShipmentFilter


class IsOperationsManagerOrDeliveryOperator(IsOperationsManager):
    """
    Permission class allowing IsOperationsManager or IsDeliveryOperator.
    
    Allows status updates to be performed by either operations managers
    or delivery operators (the latter with role verification).
    """
    
    def has_permission(self, request, view):
        # Check if user is operations manager
        if super().has_permission(request, view):
            return True
        
        # Check if user is delivery operator
        if not request.user or not request.user.is_authenticated:
            return False
        
        try:
            profile = request.user.profile
            return profile.role == 'delivery_operator'
        except AttributeError:
            return False
        except:
            return False


class ShipmentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Shipment management.
    
    Provides REST API endpoints for:
    - Listing shipments (GET /api/shipments/)
    - Creating shipments (POST /api/shipments/)
    - Retrieving shipment details (GET /api/shipments/{id}/)
    - Updating shipments (PUT /api/shipments/{id}/)
    - Deleting (canceling) shipments (DELETE /api/shipments/{id}/)
    - Updating shipment status (POST /api/shipments/{id}/status/)
    - Viewing shipment events (GET /api/shipments/{id}/events/)
    """
    
    queryset = Shipment.objects.all()
    serializer_class = ShipmentSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = ShipmentFilter
    search_fields = ['tracking_reference', 'sender_name', 'recipient_name', 'origin', 'destination']
    ordering_fields = ['created_at', 'status', 'expected_delivery_date']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        """
        Return appropriate serializer based on action.
        
        List action uses simplified ShipmentListSerializer.
        All other actions use full ShipmentSerializer.
        """
        if self.action == 'list':
            return ShipmentListSerializer
        return ShipmentSerializer
    
    def get_permissions(self):
        """
        Return permission classes based on action.
        
        Permissions:
        - List/Retrieve/Events: IsAuthenticated
        - Create/Update/Delete: IsOperationsManager
        - Status update: IsOperationsManagerOrDeliveryOperator
        """
        if self.action in ['list', 'retrieve', 'events']:
            permission_classes = [IsAuthenticated]
        elif self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [IsOperationsManager]
        elif self.action == 'update_status':
            permission_classes = [IsOperationsManagerOrDeliveryOperator]
        else:
            permission_classes = [IsAuthenticated]
        
        return [permission() for permission in permission_classes]
    
    def list(self, request, *args, **kwargs):
        """
        List all shipments with filtering, search, ordering, and pagination.
        
        Query parameters:
        - status: Filter by status (PENDING, CONFIRMED, PICKED_UP, IN_TRANSIT, OUT_FOR_DELIVERY, DELIVERED, DELAYED, CANCELLED)
        - customer: Filter by customer UUID
        - created_at__gte: Filter by creation date (greater than or equal)
        - created_at__lte: Filter by creation date (less than or equal)
        - expected_delivery_date__gte: Filter by expected delivery date (gte)
        - expected_delivery_date__lte: Filter by expected delivery date (lte)
        - is_delayed: Filter for DELAYED status (true/false)
        - is_delivered: Filter for DELIVERED status (true/false)
        - overdue: Filter for overdue shipments (true/false)
        - search: Search by tracking reference, sender name, recipient name, origin, destination
        - ordering: Order results by created_at, status, expected_delivery_date
        - page: Page number (default 1)
        - page_size: Number of results per page (default 20)
        """
        return super().list(request, *args, **kwargs)
    
    def create(self, request, *args, **kwargs):
        """
        Create a new shipment.
        
        Request body:
        {
            "customer": "uuid",
            "sender_name": "John Doe",
            "sender_contact": "john@example.com",
            "sender_phone": "+260978111111",
            "recipient_name": "Jane Doe",
            "recipient_contact": "jane@example.com",
            "recipient_phone": "+260978222222",
            "origin": "Lusaka",
            "destination": "Kitwe",
            "description": "Electronics shipment",
            "quantity": 5,
            "weight_kg": "10.50",
            "expected_delivery_date": "2024-12-25T18:00:00Z"
        }
        
        Response: 201 Created with shipment details including:
        - tracking_reference: Generated in format ZAM-YYYYMMDD-XXXXX
        - status: PENDING
        - created_by: Authenticated user
        - events: Initial PENDING event
        """
        return super().create(request, *args, **kwargs)
    
    def retrieve(self, request, *args, **kwargs):
        """
        Retrieve shipment details with full information including events.
        
        Returns:
        {
            "id": "uuid",
            "tracking_reference": "ZAM-20241218-ABC123",
            "customer": "uuid",
            "customer_name": "Customer Name",
            ...
            "events": [
                {
                    "id": "uuid",
                    "event_type": "status_change",
                    "previous_status": null,
                    "new_status": "PENDING",
                    "notes": "Shipment created",
                    "created_by_user": "John Doe",
                    "timestamp": "2024-12-18T10:00:00Z"
                }
            ]
        }
        """
        return super().retrieve(request, *args, **kwargs)
    
    def update(self, request, *args, **kwargs):
        """
        Update shipment details.
        
        Allowed fields: description, expected_delivery_date
        Cannot update shipment in CANCELLED or DELIVERED status.
        
        Request body:
        {
            "description": "Updated description",
            "expected_delivery_date": "2024-12-26T18:00:00Z"
        }
        """
        return super().update(request, *args, **kwargs)
    
    def destroy(self, request, *args, **kwargs):
        """
        Cancel (soft delete) a shipment.
        
        Sets status to CANCELLED instead of deleting the record.
        Creates a ShipmentEvent with event_type='status_change' and status=CANCELLED.
        
        Returns: 204 No Content
        """
        shipment = self.get_object()
        
        # Validate that shipment can be cancelled
        if shipment.status == 'DELIVERED':
            raise ValidationError({'detail': 'Cannot cancel a delivered shipment.'})
        if shipment.status == 'CANCELLED':
            raise ValidationError({'detail': 'Shipment is already cancelled.'})
        
        # Store old status for event creation
        old_status = shipment.status
        
        # Soft delete: set status to CANCELLED
        shipment.status = 'CANCELLED'
        shipment.save()
        
        # Create ShipmentEvent for cancellation
        ShipmentEvent.objects.create(
            shipment=shipment,
            event_type='status_change',
            previous_status=old_status,
            new_status='CANCELLED',
            notes='Shipment cancelled',
            created_by=request.user
        )
        
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=True, methods=['post'], url_path='status', url_name='status')
    def update_status(self, request, pk=None):
        """
        Update shipment status with validation.
        
        Validates status transition using VALID_TRANSITIONS.
        Creates ShipmentEvent on status change.
        Logs action to AuditLog (future enhancement).
        
        Request body:
        {
            "status": "IN_TRANSIT",
            "notes": "Picked up from warehouse"
        }
        
        Response:
        {
            "id": "uuid",
            "tracking_reference": "ZAM-20241218-ABC123",
            "status": "IN_TRANSIT",
            "events": [...],
            "message": "Status updated successfully"
        }
        
        Raises:
        - 400 Bad Request: Invalid status or transition
        - 404 Not Found: Shipment not found
        """
        shipment = self.get_object()
        new_status = request.data.get('status')
        notes = request.data.get('notes', '')
        
        # Validate status is provided
        if not new_status:
            raise ValidationError({'status': 'Status field is required.'})
        
        # Validate status is valid
        valid_statuses = dict(Shipment.STATUS_CHOICES).keys()
        if new_status not in valid_statuses:
            raise ValidationError({'status': f'Invalid status: {new_status}'})
        
        # Validate status transition
        if new_status not in shipment.VALID_TRANSITIONS.get(shipment.status, []):
            valid_next = shipment.VALID_TRANSITIONS.get(shipment.status, [])
            raise ValidationError({
                'status': f'Cannot transition from {shipment.status} to {new_status}. '
                         f'Valid transitions: {", ".join(valid_next)}'
            })
        
        # Update status and create event
        with transaction.atomic():
            old_status = shipment.status
            shipment.status = new_status
            shipment.save(update_fields=['status', 'updated_at'])
            
            # Create ShipmentEvent
            ShipmentEvent.objects.create(
                shipment=shipment,
                event_type='status_change',
                previous_status=old_status,
                new_status=new_status,
                notes=notes or f'Status changed from {old_status} to {new_status}',
                created_by=request.user
            )
        
        # Return updated shipment
        serializer = ShipmentSerializer(shipment, context={'request': request})
        return Response({
            **serializer.data,
            'message': 'Status updated successfully'
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated])
    def events(self, request, pk=None):
        """
        Get shipment event history.
        
        Returns all events for the shipment in reverse chronological order.
        
        Returns:
        [
            {
                "id": "uuid",
                "event_type": "status_change",
                "event_type_display": "Status Change",
                "previous_status": "PENDING",
                "new_status": "CONFIRMED",
                "notes": "Status changed from PENDING to CONFIRMED",
                "created_by_user": "John Doe",
                "timestamp": "2024-12-18T10:30:00Z"
            },
            ...
        ]
        """
        shipment = self.get_object()
        events = shipment.events.all()
        serializer = ShipmentEventSerializer(events, many=True, context={'request': request})
        return Response(serializer.data)
