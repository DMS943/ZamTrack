"""
Authentication URL endpoints.
"""
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from ..views import (
    RegisterView,
    LoginView,
    LogoutView,
    CurrentUserView,
    ChangePasswordView,
)

urlpatterns = [
    # User registration and authentication
    path('register', RegisterView.as_view(), name='register'),
    path('login', LoginView.as_view(), name='login'),
    path('logout', LogoutView.as_view(), name='logout'),
    
    # User profile
    path('me', CurrentUserView.as_view(), name='current_user'),
    path('password/change', ChangePasswordView.as_view(), name='change_password'),
    
    # Token management
    path('token/refresh', TokenRefreshView.as_view(), name='token_refresh'),
]
