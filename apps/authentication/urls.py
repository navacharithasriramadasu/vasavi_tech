"""
URL configuration for Authentication app
"""

from django.urls import path
from . import views

app_name = 'authentication'

urlpatterns = [
    # Authentication endpoints
    # Use the simplified, working token-based login view
    path('login/', views.CustomTokenObtainPairView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('token/', views.CustomTokenObtainPairView.as_view(), name='token-obtain-pair'),
    path('token/refresh/', views.CustomTokenObtainPairView.as_view(), name='token-refresh'),
    path('simple-login/', views.SimpleLoginView.as_view(), name='simple-login'),
    
    # Profile management
    path('profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('change-password/', views.change_password, name='change-password'),
    path('permissions/', views.user_permissions, name='user-permissions'),
    
    # Demo users
    path('create-demo/', views.create_demo_users, name='create-demo'),
]
