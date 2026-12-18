"""
Filters for Delivery models using django-filter.
"""
import django_filters
from django.db.models import Q
from .models import DeliveryAssignment


class DeliveryAssignmentFilter(django_filters.FilterSet):
    """
    Filter for DeliveryAssignment queryset.
    
    Supports filtering by:
    - status: Exact match on delivery status
    - operator: Foreign key filter for delivery operator
    - shipment: Foreign key filter for shipment
    - assigned_at: Date range filter
    - completed_at: Date range filter
    - is_completed: Boolean filter for completed deliveries
    - is_failed: Boolean filter for failed deliveries
    - is_pending: Boolean filter for pending deliveries (ASSIGNED or IN_PROGRESS)
    """
    
    # Exact match filters
    status = django_filters.ChoiceFilter(
        choices=DeliveryAssignment.STATUS_CHOICES,
        field_name='status',
        help_text='Filter by delivery status'
    )
    
    operator = django_filters.ModelChoiceFilter(
        field_name='operator',
        queryset=None,  # Will be populated in __init__
        help_text='Filter by delivery operator'
    )
    
    shipment = django_filters.ModelChoiceFilter(
        field_name='shipment',
        queryset=None,  # Will be populated in __init__
        help_text='Filter by shipment'
    )
    
    # Date range filters
    assigned_at = django_filters.DateFromToRangeFilter(
        field_name='assigned_at',
        help_text='Filter by assignment date range'
    )
    
    completed_at = django_filters.DateFromToRangeFilter(
        field_name='completed_at',
        help_text='Filter by completion date range'
    )
    
    # Boolean filters for common queries
    is_completed = django_filters.BooleanFilter(
        method='filter_is_completed',
        help_text='Filter completed deliveries'
    )
    
    is_failed = django_filters.BooleanFilter(
        method='filter_is_failed',
        help_text='Filter failed deliveries'
    )
    
    is_pending = django_filters.BooleanFilter(
        method='filter_is_pending',
        help_text='Filter pending deliveries (ASSIGNED or IN_PROGRESS)'
    )
    
    class Meta:
        model = DeliveryAssignment
        fields = [
            'status',
            'operator',
            'shipment',
            'assigned_at',
            'completed_at',
        ]
    
    def __init__(self, *args, **kwargs):
        """Initialize filters with querysets."""
        super().__init__(*args, **kwargs)
        
        # Populate operator choices with active delivery operators
        from django.contrib.auth.models import User
        self.filters['operator'].field.queryset = User.objects.filter(
            profile__role='delivery_operator',
            profile__is_active=True
        )
        
        # Populate shipment choices
        from apps.shipments.models import Shipment
        self.filters['shipment'].field.queryset = Shipment.objects.all()
    
    def filter_is_completed(self, queryset, name, value):
        """Filter for completed deliveries."""
        if value:
            return queryset.filter(status='COMPLETED')
        return queryset.exclude(status='COMPLETED')
    
    def filter_is_failed(self, queryset, name, value):
        """Filter for failed deliveries."""
        if value:
            return queryset.filter(status='FAILED')
        return queryset.exclude(status='FAILED')
    
    def filter_is_pending(self, queryset, name, value):
        """Filter for pending deliveries."""
        if value:
            return queryset.filter(Q(status='ASSIGNED') | Q(status='IN_PROGRESS'))
        return queryset.exclude(Q(status='ASSIGNED') | Q(status='IN_PROGRESS'))
