"""
URL configuration for ZamTrack project.
"""
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from django.conf import settings

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # API Schema (Swagger, ReDoc)
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    
    # API endpoints
    path('api/auth/', include('apps.core.urls.auth')),
    path('api/shipments/', include('apps.shipments.urls')),
    path('api/deliveries/', include('apps.deliveries.urls')),
    path('api/customers/', include('apps.customers.urls')),
    path('api/tracking/', include('apps.tracking.urls')),
    path('api/reports/', include('apps.reports.urls')),
    path('api/users/', include('apps.core.urls.users')),
]

if settings.DEBUG:
    import debug_toolbar
    urlpatterns = [
        path('__debug__/', include(debug_toolbar.urls)),
    ] + urlpatterns
