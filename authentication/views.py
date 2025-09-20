from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from datetime import timedelta
import uuid
from .models import User, UserProfile, UserSession
from .serializers import (
    UserSerializer, UserProfileSerializer, UserSignupSerializer,
    PasswordChangeSerializer, PasswordResetSerializer, PasswordResetConfirmSerializer,
    UserSessionSerializer, EmailAuthTokenSerializer
)
from .permissions import IsOwnerOrAdmin, IsCabinetMember, IsAdminOrSuperUser, CanManageUsersInCabinet

class UserSignupView(generics.CreateAPIView):
    """User registration endpoint"""
    serializer_class = UserSignupSerializer
    permission_classes = [permissions.AllowAny]
    
    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Create user
        user = serializer.save()
        
        # Create user profile only if user has a cabinet
        if user.cabinet:
            UserProfile.objects.create(
                user=user,
                cabinet=user.cabinet
            )
        
        # Generate token
        token, _ = Token.objects.get_or_create(user=user)
        
        return Response({
            'message': 'User created successfully',
            'token': token.key,
            'user': UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)

class UserLoginView(ObtainAuthToken):
    """User login endpoint"""
    serializer_class = EmailAuthTokenSerializer
    permission_classes = [permissions.AllowAny]
    
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        
        # Check if account is locked
        if user.is_locked():
            return Response({
                'error': 'Account is locked due to multiple failed login attempts'
            }, status=status.HTTP_423_LOCKED)
        
        # Check if account is active
        if not user.is_active:
            return Response({
                'error': 'Account is deactivated'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        # Reset failed login attempts on successful login
        user.failed_login_attempts = 0
        user.locked_until = None
        user.last_login_ip = self.get_client_ip(request)
        user.save()
        
        # Generate or get token
        token, _ = Token.objects.get_or_create(user=user)
        
        # Create session record only if user has a cabinet
        if user.cabinet:
            UserSession.objects.create(
                user=user,
                cabinet=user.cabinet,
                session_key=token.key,
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                expires_at=timezone.now() + timedelta(hours=24)
            )
        
        return Response({
            'token': token.key,
            'user': UserSerializer(user).data
        })
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

class UserLogoutView(generics.GenericAPIView):
    """User logout endpoint"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        # Delete the token
        try:
            request.user.auth_token.delete()
        except Exception:
            pass
        
        # Mark session as inactive if it exists
        try:
            UserSession.objects.filter(
                user=request.user,
                session_key=request.auth.key
            ).update(is_active=False)
        except Exception:
            pass
        
        logout(request)
        return Response({'message': 'Logged out successfully'})

class TokenRefreshView(generics.GenericAPIView):
    """Token refresh endpoint"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        # Create new token
        old_token = request.auth
        new_token, _ = Token.objects.get_or_create(user=request.user)
        
        # Delete old token
        if old_token and old_token != new_token:
            old_token.delete()
        
        # Update session if it exists
        try:
            UserSession.objects.filter(
                user=request.user,
                session_key=old_token.key if old_token else None
            ).update(
                session_key=new_token.key,
                expires_at=timezone.now() + timedelta(hours=24)
            )
        except Exception:
            pass
        
        return Response({
            'token': new_token.key,
            'user': UserSerializer(request.user).data
        })

class CurrentUserView(generics.RetrieveUpdateAPIView):
    """Get and update current user information"""
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        return self.request.user

class UserListView(generics.ListCreateAPIView):
    """List and create users (admin only)"""
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_permissions(self):
        """Override permissions based on request method"""
        return [IsAuthenticated()]
    
    def get_queryset(self):
        """Filter queryset based on user permissions"""
        user = self.request.user
        
        # Superusers can see all users
        if user.is_superuser:
            return User.objects.all().select_related('cabinet', 'profile')
        
        # Admins can see users in their cabinet
        if user.is_admin and user.cabinet:
            return User.objects.filter(cabinet=user.cabinet).select_related('cabinet', 'profile')
        
        # Regular users can only see themselves
        return User.objects.filter(id=user.id).select_related('cabinet', 'profile')
    
    def perform_create(self, serializer):
        """Override create to set cabinet for non-superuser admins"""
        user = self.request.user
        
        # Superusers can create users in any cabinet
        if user.is_superuser:
            serializer.save()
        # Admins can only create users in their own cabinet
        elif user.is_admin and user.cabinet:
            serializer.save(cabinet=user.cabinet)
        else:
            # This shouldn't happen due to permissions, but just in case
            raise PermissionError("Only admins can create users")

class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Get, update, and delete user information"""
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    queryset = User.objects.all()
    lookup_field = 'pk'
    
    def get_permissions(self):
        """Override permissions based on request method"""
        return [IsAuthenticated()]
    
    def get_queryset(self):
        """Filter queryset based on user permissions"""
        user = self.request.user
        
        # Superusers can see all users
        if user.is_superuser:
            return User.objects.all().select_related('cabinet', 'profile')
        
        # Admins can see users in their cabinet
        if user.is_admin and user.cabinet:
            return User.objects.filter(cabinet=user.cabinet).select_related('cabinet', 'profile')
        
        # Regular users can only see themselves
        return User.objects.filter(id=user.id).select_related('cabinet', 'profile')
    
    def get_object(self):
        """Override get_object to check permissions"""
        obj = super().get_object()
        user = self.request.user
        
        # Superusers can access any user
        if user.is_superuser:
            return obj
        
        # Admins can access users in their cabinet
        if user.is_admin and user.cabinet and obj.cabinet == user.cabinet:
            return obj
        
        # Users can only access their own profile
        if obj.id == user.id:
            return obj
        
        # If none of the above, raise permission denied
        from rest_framework.exceptions import PermissionDenied
        raise PermissionDenied("You don't have permission to access this user.")
    
    def perform_update(self, serializer):
        """Override update to enforce cabinet restrictions for non-superuser admins"""
        user = self.request.user
        obj = self.get_object()
        
        # Superusers can update any user
        if user.is_superuser:
            serializer.save()
        # Admins can only update users in their cabinet
        elif user.is_admin and user.cabinet and obj.cabinet == user.cabinet:
            # Prevent admins from changing cabinet
            serializer.save(cabinet=user.cabinet)
        # Users can only update their own profile
        elif obj.id == user.id:
            serializer.save()
        else:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to update this user.")
    
    def perform_destroy(self, instance):
        """Override destroy to enforce admin-only deletion"""
        user = self.request.user
        
        # Superusers can delete any user
        if user.is_superuser:
            instance.delete()
        # Admins can only delete users in their cabinet
        elif user.is_admin and user.cabinet and instance.cabinet == user.cabinet:
            instance.delete()
        else:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only admins can delete users.")

class UserProfileView(generics.RetrieveUpdateAPIView):
    """Get and update user profile"""
    serializer_class = UserProfileSerializer
    permission_classes = [IsOwnerOrAdmin]
    
    def get_object(self):
        user_id = self.kwargs.get('pk')
        user = User.objects.get(id=user_id)
        profile, _ = UserProfile.objects.get_or_create(user=user)
        return profile

class PasswordChangeView(generics.GenericAPIView):
    """Change user password"""
    serializer_class = PasswordChangeSerializer
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        old_password = serializer.validated_data['old_password']
        new_password = serializer.validated_data['new_password']
        
        # Verify old password
        if not user.check_password(old_password):
            return Response({
                'error': 'Current password is incorrect'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate new password
        try:
            validate_password(new_password, user)
        except ValidationError as e:
            return Response({
                'error': 'New password is not valid',
                'details': e.messages
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Set new password
        user.set_password(new_password)
        user.save()
        
        return Response({'message': 'Password changed successfully'})

class PasswordResetView(generics.GenericAPIView):
    """Request password reset"""
    serializer_class = PasswordResetSerializer
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email']
        try:
            user = User.objects.get(email=email, is_active=True)
            # Here you would typically send a password reset email
            # For now, we'll just return a success message
            return Response({
                'message': 'If an account with this email exists, a password reset link has been sent.'
            })
        except User.DoesNotExist:
            # Don't reveal whether the email exists or not
            return Response({
                'message': 'If an account with this email exists, a password reset link has been sent.'
            })

class PasswordResetConfirmView(generics.GenericAPIView):
    """Confirm password reset with token"""
    serializer_class = PasswordResetConfirmSerializer
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Here you would typically verify the reset token
        # For now, we'll just return a success message
        return Response({
            'message': 'Password reset successful'
        })

class UserSessionListView(generics.ListAPIView):
    """List user sessions"""
    serializer_class = UserSessionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.is_admin:
            return UserSession.objects.all().select_related('user', 'cabinet')
        return UserSession.objects.filter(user=self.request.user).select_related('cabinet')

class UserSessionDetailView(generics.RetrieveDestroyAPIView):
    """Get and delete user session"""
    serializer_class = UserSessionSerializer
    permission_classes = [IsOwnerOrAdmin]
    queryset = UserSession.objects.all()
    lookup_field = 'pk'
    
    def get_queryset(self):
        return UserSession.objects.all().select_related('user', 'cabinet')

class AdminUserManagementView(generics.ListCreateAPIView):
    """Admin-only user management endpoint"""
    serializer_class = UserSerializer
    permission_classes = [IsAdminOrSuperUser]
    
    def get_queryset(self):
        """Filter queryset based on admin permissions"""
        user = self.request.user
        
        # Superusers can see all users
        if user.is_superuser:
            return User.objects.all().select_related('cabinet', 'profile')
        
        # Admins can see users in their cabinet
        if user.is_admin and user.cabinet:
            return User.objects.filter(cabinet=user.cabinet).select_related('cabinet', 'profile')
        
        # Fallback - should not happen due to permissions
        return User.objects.none()
    
    def perform_create(self, serializer):
        """Override create to set cabinet for non-superuser admins"""
        user = self.request.user
        
        # Superusers can create users in any cabinet
        if user.is_superuser:
            serializer.save()
        # Admins can only create users in their own cabinet
        elif user.is_admin and user.cabinet:
            serializer.save(cabinet=user.cabinet)
        else:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only admins can create users")

class AdminUserDetailManagementView(generics.RetrieveUpdateDestroyAPIView):
    """Admin-only user detail management endpoint"""
    serializer_class = UserSerializer
    permission_classes = [CanManageUsersInCabinet]
    queryset = User.objects.all()
    lookup_field = 'pk'
    
    def get_queryset(self):
        """Filter queryset based on admin permissions"""
        user = self.request.user
        
        # Superusers can see all users
        if user.is_superuser:
            return User.objects.all().select_related('cabinet', 'profile')
        
        # Admins can see users in their cabinet
        if user.is_admin and user.cabinet:
            return User.objects.filter(cabinet=user.cabinet).select_related('cabinet', 'profile')
        
        # Fallback - should not happen due to permissions
        return User.objects.none()
    
    def perform_update(self, serializer):
        """Override update to enforce cabinet restrictions for non-superuser admins"""
        user = self.request.user
        obj = self.get_object()
        
        # Superusers can update any user
        if user.is_superuser:
            serializer.save()
        # Admins can only update users in their cabinet
        elif user.is_admin and user.cabinet and obj.cabinet == user.cabinet:
            # Prevent admins from changing cabinet
            serializer.save(cabinet=user.cabinet)
        else:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to update this user.")
    
    def perform_destroy(self, instance):
        """Override destroy to enforce admin-only deletion"""
        user = self.request.user
        
        # Superusers can delete any user
        if user.is_superuser:
            instance.delete()
        # Admins can only delete users in their cabinet
        elif user.is_admin and user.cabinet and instance.cabinet == user.cabinet:
            instance.delete()
        else:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only admins can delete users.")
