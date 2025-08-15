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
from .permissions import IsOwnerOrAdmin, IsCabinetMember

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
        token, created = Token.objects.get_or_create(user=user)
        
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
        token, created = Token.objects.get_or_create(user=user)
        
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
        except:
            pass
        
        # Mark session as inactive if it exists
        try:
            UserSession.objects.filter(
                user=request.user,
                session_key=request.auth.key
            ).update(is_active=False)
        except:
            pass
        
        logout(request)
        return Response({'message': 'Logged out successfully'})

class TokenRefreshView(generics.GenericAPIView):
    """Token refresh endpoint"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        # Create new token
        old_token = request.auth
        new_token, created = Token.objects.get_or_create(user=request.user)
        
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
        except:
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

class UserListView(generics.ListAPIView):
    """List users (admin only)"""
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]
    
    def get_queryset(self):
        return User.objects.all().select_related('cabinet', 'profile')

class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Get, update, and delete user information"""
    serializer_class = UserSerializer
    permission_classes = [IsOwnerOrAdmin]
    queryset = User.objects.all()
    lookup_field = 'pk'
    
    def get_queryset(self):
        return User.objects.all().select_related('cabinet', 'profile')

class UserProfileView(generics.RetrieveUpdateAPIView):
    """Get and update user profile"""
    serializer_class = UserProfileSerializer
    permission_classes = [IsOwnerOrAdmin]
    
    def get_object(self):
        user_id = self.kwargs.get('pk')
        user = User.objects.get(id=user_id)
        profile, created = UserProfile.objects.get_or_create(user=user)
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
        user = self.request.user
        if user.is_admin:
            return UserSession.objects.all().select_related('user', 'cabinet')
        return UserSession.objects.filter(user=user).select_related('cabinet')

class UserSessionDetailView(generics.RetrieveDestroyAPIView):
    """Get and delete user session"""
    serializer_class = UserSessionSerializer
    permission_classes = [IsOwnerOrAdmin]
    queryset = UserSession.objects.all()
    lookup_field = 'pk'
    
    def get_queryset(self):
        return UserSession.objects.all().select_related('user', 'cabinet')
