from django.urls import path
from . import views

app_name = 'authentication'

urlpatterns = [
    # Authentication endpoints
    path('signup/', views.UserSignupView.as_view(), name='user_signup'),
    path('login/', views.UserLoginView.as_view(), name='user_login'),
    path('logout/', views.UserLogoutView.as_view(), name='user_logout'),
    path('refresh/', views.TokenRefreshView.as_view(), name='token_refresh'),
    
    # User management
    path('users/', views.UserListView.as_view(), name='user_list'),
    path('users/<uuid:pk>/', views.UserDetailView.as_view(), name='user_detail'),
    path('users/<uuid:pk>/profile/', views.UserProfileView.as_view(), name='user_profile'),
    path('users/me/', views.CurrentUserView.as_view(), name='current_user'),
    
    # Admin user management
    path('admin/users/', views.AdminUserManagementView.as_view(), name='admin_user_management'),
    path('admin/users/<uuid:pk>/', views.AdminUserDetailManagementView.as_view(), name='admin_user_detail_management'),
    
    # Password management
    path('password/change/', views.PasswordChangeView.as_view(), name='password_change'),
    path('password/reset/', views.PasswordResetView.as_view(), name='password_reset'),
    path('password/reset/confirm/', views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    
    # Session management
    path('sessions/', views.UserSessionListView.as_view(), name='user_sessions'),
    path('sessions/<uuid:pk>/', views.UserSessionDetailView.as_view(), name='user_session_detail'),
]
