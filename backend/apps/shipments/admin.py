"""
Admin configuration for Shipment models.
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import Shipment, ShipmentEvent


class ShipmentEventInline(admin.TabularInline):
    """Inline admin for ShipmentEvent."""
    
    model = ShipmentEvent
    extra = 0
    readonly_fields = [
        'id',
        'event_type',
        'previous_status',
        'new_status',
        'notes',
        'created_by',
        'timestamp',
    ]
    can_delete = False
    ordering = ['-timestamp']


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    """Admin interface for Shipment model."""
    
    list_display = [
        'tracking_reference',
        'customer_name',
        'recipient_name',
        'origin_destination',
        'status_badge',
        'created_at',
    ]
    list_filter = [
        'status',
        'created_at',
        'expected_delivery_date',
        'customer',
    ]
    search_fields = [
        'tracking_reference',
        'customer__name',
        'sender_name',
        'recipient_name',
        'origin',
        'destination',
    ]
    readonly_fields = [
        'id',
        'tracking_reference',
        'created_at',
        'updated_at',
        'created_by',
    ]
    fieldsets = (
        ('Tracking Information', {
            'fields': (
                'id',
                'tracking_reference',
                'customer',
                'status',
                'created_by',
            )
        }),
        ('Sender Information', {
            'fields': (
                'sender_name',
                'sender_contact',
                'sender_phone',
            )
        }),
        ('Recipient Information', {
            'fields': (
                'recipient_name',
                'recipient_contact',
                'recipient_phone',
            )
        }),
        ('Shipment Details', {
            'fields': (
                'origin',
                'destination',
                'description',
                'quantity',
                'weight_kg',
            )
        }),
        ('Timeline', {
            'fields': (
                'expected_delivery_date',
                'actual_delivery_date',
            )
        }),
        ('Timestamps', {
            'fields': (
                'created_at',
                'updated_at',
            ),
            'classes': ('collapse',)
        }),
    )
    inlines = [ShipmentEventInline]
    ordering = ['-created_at']
    date_hierarchy = 'created_at'
    actions = ['mark_as_delivered', 'mark_as_delayed', 'mark_as_cancelled']
    
    def customer_name(self, obj):
        """Display customer name."""
        return obj.customer.name
    customer_name.short_description = 'Customer'
    
    def origin_destination(self, obj):
        """Display origin and destination."""
        return f"{obj.origin} → {obj.destination}"
    origin_destination.short_description = 'Route'
    
    def status_badge(self, obj):
        """Display status as a colored badge."""
        colors = {
            'PENDING': '#FFA500',
            'CONFIRMED': '#87CEEB',
            'PICKED_UP': '#90EE90',
            'IN_TRANSIT': '#1E90FF',
            'OUT_FOR_DELIVERY': '#FFD700',
            'DELIVERED': '#00C851',
            'DELAYED': '#FF4444',
            'CANCELLED': '#808080',
        }
        color = colors.get(obj.status, '#000000')
        return format_html(
            '<span style="background-color: {}; padding: 3px 10px; border-radius: 3px; color: white;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def mark_as_delivered(self, request, queryset):
        """Admin action to mark shipments as delivered."""
        updated = queryset.update(
            status='DELIVERED',
            actual_delivery_date=__import__('django.utils.timezone', fromlist=['now']).now()
        )
        self.message_user(request, f"{updated} shipment(s) marked as delivered.")
    mark_as_delivered.short_description = "Mark selected shipments as Delivered"
    
    def mark_as_delayed(self, request, queryset):
        """Admin action to mark shipments as delayed."""
        updated = queryset.update(status='DELAYED')
        self.message_user(request, f"{updated} shipment(s) marked as delayed.")
    mark_as_delayed.short_description = "Mark selected shipments as Delayed"
    
    def mark_as_cancelled(self, request, queryset):
        """Admin action to mark shipments as cancelled."""
        updated = queryset.update(status='CANCELLED')
        self.message_user(request, f"{updated} shipment(s) marked as cancelled.")
    mark_as_cancelled.short_description = "Mark selected shipments as Cancelled"


@admin.register(ShipmentEvent)
class ShipmentEventAdmin(admin.ModelAdmin):
    """Admin interface for ShipmentEvent model."""
    
    list_display = [
        'shipment_ref',
        'event_type',
        'status_transition',
        'created_by',
        'timestamp',
    ]
    list_filter = [
        'event_type',
        'timestamp',
    ]
    search_fields = [
        'shipment__tracking_reference',
        'notes',
    ]
    readonly_fields = [
        'id',
        'shipment',
        'event_type',
        'previous_status',
        'new_status',
        'notes',
        'created_by',
        'timestamp',
    ]
    fieldsets = (
        ('Event Information', {
            'fields': (
                'id',
                'shipment',
                'event_type',
                'timestamp',
            )
        }),
        ('Status Change', {
            'fields': (
                'previous_status',
                'new_status',
            ),
            'classes': ('collapse',)
        }),
        ('Details', {
            'fields': (
                'notes',
                'created_by',
            )
        }),
    )
    ordering = ['-timestamp']
    date_hierarchy = 'timestamp'
    can_delete = False
    
    def shipment_ref(self, obj):
        """Display shipment tracking reference."""
        return obj.shipment.tracking_reference
    shipment_ref.short_description = 'Shipment'
    
    def status_transition(self, obj):
        """Display status transition for status_change events."""
        if obj.event_type == 'status_change':
            return f"{obj.previous_status} → {obj.new_status}"
        return obj.get_event_type_display()
    status_transition.short_description = 'Transition'
