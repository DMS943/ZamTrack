"""Delivery management URL endpoints."""
from django.urls import path, include
from rest_framework.routers import SimpleRouter
from .views import DeliveryAssignmentViewSet

# Create router and register viewsets
router = SimpleRouter()
router.register('', DeliveryAssignmentViewSet, basename='delivery')

urlpatterns = [
    path('', include(router.urls)),
]
