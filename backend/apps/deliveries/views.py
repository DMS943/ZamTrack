"""
Views for delivery management endpoints.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404

from apps.core.permissions import IsOperationsManager, IsOperator
from apps.core.models import AuditLog
from apps.shipments.models import Shipment
from .models import DeliveryAssignment, ProofOfDelivery
from .serializers import (
    DeliveryListSerializer,
    DeliveryAssignmentSerializer,
    DeliveryAssignmentDetailSerializer,
    ProofOfDeliverySerializer,
    StatusUpdateSerializer,
    ProofOfDeliveryCreateSerializer,
)
from .filters import DeliveryAssignmentFilter


class DeliveryAssignmentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing delivery assignments.
    
    Provides endpoints for:
    - Listing deliveries (filtered by role/operator)
    - Creating delivery assignments (operations managers only)
    - Retrieving delivery details
    - Updating delivery information (operations managers)
    - Canceling delivery assignments (delete)
    - Managing delivery status with valid state transitions
    - Uploading and retrieving proof of delivery
    
    Filtering:
    - By status (ASSIGNED, IN_PROGRESS, COMPLETED, FAILED)
    - By operator (managers see all, operators see own)
    - By shipment
    - By date ranges (assigned_at, completed_at)
    - By custom boolean filters (is_completed, is_failed, is_pending)
    
    Operators can only view and act on their own delivery assignments.
    Managers can view all deliveries and assign them.
    """
    
    queryset = DeliveryAssignment.objects.select_related('operator', 'shipment').all()
    
    # Filter and ordering
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = DeliveryAssignmentFilter
    ordering_fields = ['assigned_at', 'completed_at', 'status']
    ordering = ['-assigned_at']
    
    # Permissions
    permission_classes = [IsAuthenticated]
    
    def get_permissions(self):
        """
        Return permissions based on action.
        
        - list/retrieve: IsAuthenticated (filtered by role)
        - create: IsOperationsManager
        - update/partial_update: IsOperationsManager
        - destroy: IsOperationsManager
        - status: IsAuthenticated (operator owns delivery)
        - proof: IsOperator (operator owns delivery)
        """
        if self.action == 'create':
            permission_classes = [IsOperationsManager]
        elif self.action in ['update', 'partial_update', 'destroy']:
            permission_classes = [IsOperationsManager]
        elif self.action in ['proof']:
            permission_classes = [IsOperator]
        else:
            permission_classes = [IsAuthenticated]
        
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        """
        Filter querysets based on user role.
        
        - Admins and operations managers see all deliveries
        - Operators see only their own delivery assignments
        """
        queryset = super().get_queryset()
        
        # Staff (admin) and operations managers see all
        if self.request.user.is_staff:
            return queryset
        
        try:
            profile = self.request.user.profile
            
            # Operations managers see all
            if profile.role == 'operations_manager':
                return queryset
            
            # Operators see only their own assignments
            if profile.role == 'delivery_operator':
                return queryset.filter(operator=self.request.user)
        except AttributeError:
            pass
        
        # Default: empty queryset for unauthorized users
        return queryset.none()
    
    def get_serializer_class(self):
        """
        Return serializer based on action.
        
        - list: DeliveryListSerializer (simplified)
        - retrieve/update/partial_update: DeliveryAssignmentDetailSerializer
        - create: DeliveryAssignmentSerializer
        - status/proof: Custom serializers
        """
        if self.action == 'list':
            return DeliveryListSerializer
        elif self.action in ['retrieve', 'update', 'partial_update']:
            return DeliveryAssignmentDetailSerializer
        elif self.action == 'status':
            return StatusUpdateSerializer
        elif self.action == 'proof':
            if self.request.method == 'POST':
                return ProofOfDeliveryCreateSerializer
            return ProofOfDeliverySerializer
        
        return DeliveryAssignmentSerializer
    
    def create(self, request, *args, **kwargs):
        """
        Create a delivery assignment.
        
        POST /api/deliveries/
        
        Request body:
        {
            "shipment": "uuid",
            "operator": 1,
            "status": "ASSIGNED",
            "notes": "Optional delivery notes"
        }
        
        Response (201 Created):
        {
            "id": "uuid",
            "shipment": "uuid",
            "shipment_tracking_ref": "ZAM-20240115-ABC12",
            "operator": 1,
            "operator_details": {...},
            "status": "ASSIGNED",
            "status_display": "Assigned",
            "assigned_at": "2024-01-15T10:30:00Z",
            "completed_at": null,
            "notes": "Optional delivery notes",
            "elapsed_time": 0,
            "proof_of_delivery": null
        }
        
        Only operations managers can create delivery assignments.
        """
        response = super().create(request, *args, **kwargs)
        
        # Create audit log
        if response.status_code == status.HTTP_201_CREATED:
            delivery_id = response.data.get('id')
            AuditLog.objects.create(
                entity_type='DeliveryAssignment',
                entity_id=str(delivery_id),
                action='create',
                user=request.user,
                changes={'operator_id': request.data.get('operator')},
                ip_address=self._get_client_ip(request),
            )
        
        return response
    
    def destroy(self, request, *args, **kwargs):
        """
        Cancel a delivery assignment (soft delete via status).
        
        DELETE /api/deliveries/{id}/
        
        Response (204 No Content)
        
        Only operations managers can cancel assignments.
        """
        instance = self.get_object()
        
        # Create audit log before deletion
        AuditLog.objects.create(
            entity_type='DeliveryAssignment',
            entity_id=str(instance.id),
            action='delete',
            user=request.user,
            changes={'status': instance.status},
            ip_address=self._get_client_ip(request),
        )
        
        return super().destroy(request, *args, **kwargs)
    
    @action(
        detail=True,
        methods=['post'],
        permission_classes=[IsAuthenticated],
        serializer_class=StatusUpdateSerializer
    )
    def status(self, request, pk=None):
        """
        Update delivery status with state machine validation.
        
        POST /api/deliveries/{id}/status/
        
        Request body:
        {
            "status": "IN_PROGRESS",
            "notes": "Arrived at destination"
        }
        
        Response (200 OK):
        {
            "id": "uuid",
            "shipment_tracking_ref": "ZAM-20240115-ABC12",
            "operator": 1,
            "status": "IN_PROGRESS",
            "status_display": "In Progress",
            "assigned_at": "2024-01-15T10:30:00Z",
            "completed_at": null,
            "updated_at": "2024-01-15T14:00:00Z",
            "notes": "Arrived at destination",
            "elapsed_time": 12600
        }
        
        Valid status transitions:
        - ASSIGNED → IN_PROGRESS, FAILED
        - IN_PROGRESS → COMPLETED, FAILED
        - COMPLETED → (no transitions allowed)
        - FAILED → (no transitions allowed)
        
        Status transitions are validated on the DeliveryAssignment model.
        Only delivery operators can update status for their own deliveries.
        Operations managers can update any delivery's status.
        
        Creates an AuditLog entry with action='status_change' including old and new status.
        """
        delivery = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        new_status = serializer.validated_data['status']
        notes = serializer.validated_data.get('notes', '')
        
        # Check permissions for operators
        if not request.user.is_staff:
            try:
                profile = request.user.profile
                if profile.role == 'delivery_operator' and delivery.operator != request.user:
                    return Response(
                        {'detail': 'You can only update status for your own deliveries.'},
                        status=status.HTTP_403_FORBIDDEN
                    )
            except AttributeError:
                return Response(
                    {'detail': 'User profile is missing.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Validate status transition
        VALID_TRANSITIONS = {
            'ASSIGNED': ['IN_PROGRESS', 'FAILED'],
            'IN_PROGRESS': ['COMPLETED', 'FAILED'],
            'COMPLETED': [],
            'FAILED': [],
        }
        
        if new_status not in VALID_TRANSITIONS.get(delivery.status, []):
            return Response(
                {
                    'detail': f'Cannot transition from {delivery.status} to {new_status}. '
                              f'Valid transitions: {VALID_TRANSITIONS.get(delivery.status, [])}',
                    'valid_transitions': VALID_TRANSITIONS.get(delivery.status, []),
                    'current_status': delivery.status,
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Store old status for audit log
        old_status = delivery.status
        
        # Update status and notes
        delivery.status = new_status
        if notes:
            delivery.notes = notes
        
        # Update timestamp on completion
        if new_status == 'COMPLETED':
            delivery.completed_at = timezone.now()
            # Update shipment status to DELIVERED
            delivery.shipment.status = 'DELIVERED'
            delivery.shipment.actual_delivery_date = timezone.now()
            delivery.shipment.save()
        elif new_status == 'FAILED':
            # Update shipment status to DELAYED
            delivery.shipment.status = 'DELAYED'
            delivery.shipment.save()
        
        delivery.save()
        
        # Create audit log
        AuditLog.objects.create(
            entity_type='DeliveryAssignment',
            entity_id=str(delivery.id),
            action='status_change',
            user=request.user,
            changes={
                'old_status': old_status,
                'new_status': new_status,
                'notes': notes,
            },
            ip_address=self._get_client_ip(request),
        )
        
        # Return updated delivery details
        return_serializer = DeliveryAssignmentDetailSerializer(delivery)
        return Response(return_serializer.data)
    
    @action(
        detail=True,
        methods=['get', 'post'],
        permission_classes=[IsOperator],
    )
    def proof(self, request, pk=None):
        """
        Retrieve proof of delivery (GET) or upload new proof (POST).
        
        GET /api/deliveries/{id}/proof/
        Returns proof of delivery details if it exists.
        
        POST /api/deliveries/{id}/proof/
        Upload proof of delivery to complete the delivery.
        
        GET Response (200 OK):
        {
            "id": "uuid",
            "shipment_tracking_ref": "ZAM-20240115-ABC12",
            "recipient_name": "John Doe",
            "signature_data": "data:image/png;base64,...",
            "delivery_notes": "Package delivered to front desk",
            "timestamp": "2024-01-15T14:30:00Z",
            "delivered_by": 1,
            "delivered_by_user": "John Smith"
        }
        
        GET Response (404 Not Found) if no proof exists yet.
        
        POST Request body:
        {
            "recipient_name": "John Doe",
            "signature_data": "data:image/png;base64,iVBORw0KGgo...",
            "delivery_notes": "Package delivered to front desk"
        }
        
        POST Response (201 Created):
        {
            "message": "Delivery completed successfully",
            "proof_of_delivery": {...},
            "delivery": {...}
        }
        
        Request validation:
        - recipient_name is required
        - signature_data must be valid base64 if provided
        - delivery must be IN_PROGRESS or ASSIGNED status
        - only the assigned operator can upload proof
        
        Side effects:
        - Sets delivery status to COMPLETED
        - Updates shipment status to DELIVERED
        - Sets completion timestamp
        - Creates AuditLog entry
        """
        if request.method == 'GET':
            return self._get_proof(request, pk)
        elif request.method == 'POST':
            return self._post_proof(request, pk)
    
    def _get_proof(self, request, pk):
        """Handle GET /api/deliveries/{id}/proof/"""
        delivery = self.get_object()
        
        # Check if operator owns this delivery
        if not request.user.is_staff and delivery.operator != request.user:
            return Response(
                {'detail': 'You can only view proof for your own deliveries.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            proof = delivery.proof_of_delivery
            serializer = ProofOfDeliverySerializer(proof)
            return Response(serializer.data)
        except ProofOfDelivery.DoesNotExist:
            return Response(
                {'detail': 'No proof of delivery found for this assignment.'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    def _post_proof(self, request, pk):
        """Handle POST /api/deliveries/{id}/proof/"""
        delivery = self.get_object()
        
        # Validate request data
        serializer = ProofOfDeliveryCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Check if operator owns this delivery
        if not request.user.is_staff and delivery.operator != request.user:
            return Response(
                {'detail': 'You can only upload proof for your own deliveries.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Validate delivery status
        if delivery.status not in ['ASSIGNED', 'IN_PROGRESS']:
            return Response(
                {
                    'detail': f'Cannot upload proof of delivery for a {delivery.status} delivery. '
                              f'Delivery must be in ASSIGNED or IN_PROGRESS status.',
                    'current_status': delivery.status,
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if proof already exists
        if hasattr(delivery, 'proof_of_delivery') and delivery.proof_of_delivery:
            return Response(
                {'detail': 'Proof of delivery already exists for this assignment.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create proof of delivery
        proof_data = serializer.validated_data
        old_status = delivery.status
        
        proof = ProofOfDelivery.objects.create(
            shipment=delivery.shipment,
            delivery_assignment=delivery,
            delivered_by=request.user,
            recipient_name=proof_data['recipient_name'],
            signature_data=proof_data.get('signature_data', ''),
            delivery_notes=proof_data.get('delivery_notes', ''),
        )
        
        # Update delivery status to COMPLETED
        delivery.status = 'COMPLETED'
        delivery.completed_at = timezone.now()
        delivery.save()
        
        # Update shipment status to DELIVERED
        delivery.shipment.status = 'DELIVERED'
        delivery.shipment.actual_delivery_date = timezone.now()
        delivery.shipment.save()
        
        # Create audit log
        AuditLog.objects.create(
            entity_type='DeliveryAssignment',
            entity_id=str(delivery.id),
            action='status_change',
            user=request.user,
            changes={
                'old_status': old_status,
                'new_status': 'COMPLETED',
                'proof_of_delivery_id': str(proof.id),
                'recipient_name': proof.recipient_name,
            },
            ip_address=self._get_client_ip(request),
        )
        
        # Return success response
        proof_serializer = ProofOfDeliverySerializer(proof)
        delivery_serializer = DeliveryAssignmentDetailSerializer(delivery)
        
        return Response(
            {
                'message': 'Delivery completed successfully',
                'proof_of_delivery': proof_serializer.data,
                'delivery': delivery_serializer.data,
            },
            status=status.HTTP_201_CREATED
        )
    
    def _get_client_ip(self, request):
        """Extract client IP address from request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
