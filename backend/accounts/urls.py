"""Accounts app URLs"""
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    RegisterView, 
    UserProfileView, 
    logout_view, 
    CustomTokenObtainPairView,
    reset_password_view,
    change_password_view,
    AdminUserListCreateView,
    AdminUserDetailView,
    admin_disable_user_view,
    admin_reset_password_view
)

urlpatterns = [
    # JWT token endpoints
    path('login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('logout/', logout_view, name='logout'),
    
    # User management
    path('register/', RegisterView.as_view(), name='register'),
    path('profile/', UserProfileView.as_view(), name='profile'),
    
    # Password management
    path('reset-password/', reset_password_view, name='reset_password'),
    path('change-password/', change_password_view, name='change_password'),

    # Admin user management
    path('admin/users/', AdminUserListCreateView.as_view(), name='admin_user_list_create'),
    path('admin/users/<int:pk>/', AdminUserDetailView.as_view(), name='admin_user_detail'),
    path('admin/users/<int:user_id>/disable/', admin_disable_user_view, name='admin_user_disable'),
    path('admin/users/<int:user_id>/reset-password/', admin_reset_password_view, name='admin_user_reset_password'),
]
