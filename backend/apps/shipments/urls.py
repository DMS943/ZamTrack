"""
Shipment management URL endpoints.

Uses SimpleRouter to automatically generate REST routes for ShipmentViewSet.
Generates standard REST routes plus custom actions for status updates and event viewing.
"""
from django.urls import path, include
from rest_framework.routers import SimpleRouter
from .views import ShipmentViewSet

# Create router and register viewset
router = SimpleRouter()
router.register('', ShipmentViewSet, basename='shipment')

urlpatterns = [
    path('', include(router.urls)),
]

# This generates the following routes:
# GET    /api/shipments/ - List shipments
# POST   /api/shipments/ - Create shipment
# GET    /api/shipments/{id}/ - Retrieve shipment
# PUT    /api/shipments/{id}/ - Update shipment
# PATCH  /api/shipments/{id}/ - Partial update shipment
# DELETE /api/shipments/{id}/ - Cancel (soft delete) shipment
# POST   /api/shipments/{id}/update_status/ - Update status
# GET    /api/shipments/{id}/events/ - View shipment events

