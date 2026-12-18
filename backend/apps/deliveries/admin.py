"""
Admin configuration for Delivery models.
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import DeliveryAssignment, ProofOfDelivery


class ProofOfDeliveryInline(admin.StackedInline):
    """Inline admin for ProofOfDelivery."""
    
    model = ProofOfDelivery
    extra = 0
    readonly_fields = [
        'id',
        'timestamp',
    ]
    fields = [
        'recipient_name',
        'signature_data',
        'delivery_notes',
        'timestamp',
    ]


@admin.register(DeliveryAssignment)
class DeliveryAssignmentAdmin(admin.ModelAdmin):
    """Admin interface for DeliveryAssignment model."""
    
    list_display = [
        'shipment_ref',
        'operator_name',
        'status_badge',
        'assigned_at',
        'completed_at',
    ]
    list_filter = [
        'status',
        'assigned_at',
        'completed_at',
    ]
    search_fields = [
        'shipment__tracking_reference',
        'operator__first_name',
        'operator__last_name',
    ]
    readonly_fields = [
        'id',
        'assigned_at',
        'shipment',
    ]
    fieldsets = (
        ('Assignment Information', {
            'fields': (
                'id',
                'shipment',
                'operator',
                'status',
                'assigned_at',
            )
        }),
        ('Completion', {
            'fields': (
                'completed_at',
                'notes',
            ),
            'classes': ('collapse',)
        }),
    )
    inlines = [ProofOfDeliveryInline]
    ordering = ['-assigned_at']
    date_hierarchy = 'assigned_at'
    actions = ['mark_as_in_progress', 'mark_as_completed', 'mark_as_failed']
    
    def shipment_ref(self, obj):
        """Display shipment tracking reference."""
        return obj.shipment.tracking_reference
    shipment_ref.short_description = 'Shipment'
    
    def operator_name(self, obj):
        """Display operator name."""
        if obj.operator:
            return obj.operator.get_full_name() or obj.operator.username
        return 'Unassigned'
    operator_name.short_description = 'Operator'
    
    def status_badge(self, obj):
        """Display status as a colored badge."""
        colors = {
            'ASSIGNED': '#87CEEB',
            'IN_PROGRESS': '#FFD700',
            'COMPLETED': '#00C851',
            'FAILED': '#FF4444',
        }
        color = colors.get(obj.status, '#000000')
        return format_html(
            '<span style="background-color: {}; padding: 3px 10px; border-radius: 3px; color: white;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def mark_as_in_progress(self, request, queryset):
        """Admin action to mark assignments as in progress."""
        updated = queryset.update(status='IN_PROGRESS')
        self.message_user(request, f"{updated} assignment(s) marked as in progress.")
    mark_as_in_progress.short_description = "Mark as In Progress"
    
    def mark_as_completed(self, request, queryset):
        """Admin action to mark assignments as completed."""
        import django.utils.timezone as tz
        updated = queryset.update(
            status='COMPLETED',
            completed_at=tz.now()
        )
        self.message_user(request, f"{updated} assignment(s) marked as completed.")
    mark_as_completed.short_description = "Mark as Completed"
    
    def mark_as_failed(self, request, queryset):
        """Admin action to mark assignments as failed."""
        updated = queryset.update(status='FAILED')
        self.message_user(request, f"{updated} assignment(s) marked as failed.")
    mark_as_failed.short_description = "Mark as Failed"


@admin.register(ProofOfDelivery)
class ProofOfDeliveryAdmin(admin.ModelAdmin):
    """Admin interface for ProofOfDelivery model."""
    
    list_display = [
        'shipment_ref',
        'recipient_name',
        'operator_name',
        'timestamp',
    ]
    list_filter = [
        'timestamp',
    ]
    search_fields = [
        'shipment__tracking_reference',
        'recipient_name',
        'operator__first_name',
        'operator__last_name',
    ]
    readonly_fields = [
        'id',
        'shipment',
        'delivery_assignment',
        'delivered_by',
        'timestamp',
    ]
    fieldsets = (
        ('Proof Information', {
            'fields': (
                'id',
                'shipment',
                'delivery_assignment',
                'delivered_by',
                'timestamp',
            )
        }),
        ('Recipient & Signature', {
            'fields': (
                'recipient_name',
                'signature_data',
            )
        }),
        ('Notes', {
            'fields': (
                'delivery_notes',
            ),
            'classes': ('collapse',)
        }),
    )
    ordering = ['-timestamp']
    date_hierarchy = 'timestamp'
    can_delete = False
    
    def shipment_ref(self, obj):
        """Display shipment tracking reference."""
        return obj.shipment.tracking_reference
    shipment_ref.short_description = 'Shipment'
    
    def operator_name(self, obj):
        """Display operator name."""
        if obj.delivery_assignment.operator:
            return obj.delivery_assignment.operator.get_full_name() or obj.delivery_assignment.operator.username
        return 'Unknown'
    operator_name.short_description = 'Operator'
