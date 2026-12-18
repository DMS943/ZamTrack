"""
Filters for Shipment queryset.

Provides filtering, searching, and ordering capabilities for shipments
using django-filter with custom filter fields.
"""
import django_filters
from django.utils import timezone
from django.db.models import Q
from .models import Shipment


class ShipmentFilter(django_filters.FilterSet):
    """
    FilterSet for Shipment model.
    
    Supports filtering by:
    - status: Exact match (PENDING, CONFIRMED, PICKED_UP, IN_TRANSIT, OUT_FOR_DELIVERY, DELIVERED, DELAYED, CANCELLED)
    - customer: FK filter
    - created_at: Date range filter (gte, lte)
    - expected_delivery_date: Date range filter (gte, lte)
    - origin: Text search
    - destination: Text search
    
    Custom filters:
    - is_delayed: Boolean filter for DELAYED status
    - is_delivered: Boolean filter for DELIVERED status
    - overdue: Boolean filter for expected_delivery_date < today
    """
    
    # Standard filters
    status = django_filters.ChoiceFilter(
        choices=Shipment.STATUS_CHOICES,
        field_name='status',
        label='Shipment Status'
    )
    
    customer = django_filters.UUIDFilter(
        field_name='customer__id',
        label='Customer ID'
    )
    
    created_at = django_filters.DateFromToRangeFilter(
        field_name='created_at',
        label='Created Date Range'
    )
    
    expected_delivery_date = django_filters.DateFromToRangeFilter(
        field_name='expected_delivery_date',
        label='Expected Delivery Date Range'
    )
    
    origin = django_filters.CharFilter(
        field_name='origin',
        lookup_expr='icontains',
        label='Origin (contains)'
    )
    
    destination = django_filters.CharFilter(
        field_name='destination',
        lookup_expr='icontains',
        label='Destination (contains)'
    )
    
    # Custom filters
    is_delayed = django_filters.BooleanFilter(
        method='filter_is_delayed',
        label='Is Delayed'
    )
    
    is_delivered = django_filters.BooleanFilter(
        method='filter_is_delivered',
        label='Is Delivered'
    )
    
    overdue = django_filters.BooleanFilter(
        method='filter_overdue',
        label='Is Overdue'
    )
    
    class Meta:
        model = Shipment
        fields = ['status', 'customer', 'created_at', 'expected_delivery_date', 'origin', 'destination']
    
    def filter_is_delayed(self, queryset, name, value):
        """
        Custom filter for DELAYED status.
        
        Args:
            queryset: The queryset to filter
            name: Filter name (not used)
            value: Boolean value
        
        Returns:
            Filtered queryset
        """
        if value is True:
            return queryset.filter(status='DELAYED')
        elif value is False:
            return queryset.exclude(status='DELAYED')
        return queryset
    
    def filter_is_delivered(self, queryset, name, value):
        """
        Custom filter for DELIVERED status.
        
        Args:
            queryset: The queryset to filter
            name: Filter name (not used)
            value: Boolean value
        
        Returns:
            Filtered queryset
        """
        if value is True:
            return queryset.filter(status='DELIVERED')
        elif value is False:
            return queryset.exclude(status='DELIVERED')
        return queryset
    
    def filter_overdue(self, queryset, name, value):
        """
        Custom filter for overdue shipments.
        
        A shipment is overdue if:
        - expected_delivery_date is in the past
        - status is not DELIVERED or CANCELLED
        
        Args:
            queryset: The queryset to filter
            name: Filter name (not used)
            value: Boolean value
        
        Returns:
            Filtered queryset
        """
        now = timezone.now()
        
        if value is True:
            return queryset.filter(
                expected_delivery_date__lt=now
            ).exclude(status__in=['DELIVERED', 'CANCELLED'])
        elif value is False:
            # Not overdue means either future date or already delivered/cancelled
            return queryset.filter(
                Q(expected_delivery_date__gte=now) | Q(status__in=['DELIVERED', 'CANCELLED'])
            )
        return queryset
