"""
User management URL endpoints.
"""
from django.urls import path
from ..views import UserListView, UserDetailView

urlpatterns = [
    # User management (admin only)
    path('', UserListView.as_view(), name='user_list'),
    path('<int:user_id>/', UserDetailView.as_view(), name='user_detail'),
]
