from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.contrib.auth import authenticate
from .models import User, UserProfile, UserSession

class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    cabinet_name = serializers.CharField(source='cabinet.name', read_only=True)
    profile = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'role',
            'cabinet', 'cabinet_name', 'phone_number', 'date_of_birth', 'gender',
            'license_number', 'specialties', 'education', 'experience_years',
            'is_active', 'is_verified', 'created_at', 'updated_at', 'profile'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'is_verified']
        extra_kwargs = {
            'password': {'write_only': True}
        }
    
    def get_profile(self, obj):
        """Get user profile data"""
        try:
            return UserProfileSerializer(obj.profile).data
        except:
            return None
    
    def validate_email(self, value):
        """Validate email uniqueness"""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value
    
    def validate_username(self, value):
        """Validate username uniqueness"""
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("A user with this username already exists.")
        return value

class UserSignupSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 'password_confirm', 'first_name', 'last_name',
            'role', 'cabinet', 'phone_number', 'date_of_birth', 'gender'
        ]
        extra_kwargs = {
            'password': {'write_only': True},
            'password_confirm': {'write_only': True}
        }
    
    def validate(self, attrs):
        """Validate password confirmation"""
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords do not match.")
        return attrs
    
    def validate_password(self, value):
        """Validate password strength"""
        try:
            validate_password(value)
        except ValidationError as e:
            raise serializers.ValidationError(e.messages)
        return value
    
    def create(self, validated_data):
        """Create user with hashed password"""
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for UserProfile model"""
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    
    class Meta:
        model = UserProfile
        fields = [
            'id', 'user', 'user_name', 'emergency_contact_name', 'emergency_contact_phone',
            'emergency_contact_relationship', 'address', 'city', 'postal_code', 'country',
            'preferred_language', 'communication_preferences', 'blood_type', 'allergies',
            'medical_conditions', 'medications', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
    
    def validate_emergency_contact_phone(self, value):
        """Validate emergency contact phone format"""
        if value:
            # Basic phone validation
            if len(value) < 10:
                raise serializers.ValidationError("Phone number must be at least 10 digits.")
        return value

class PasswordChangeSerializer(serializers.Serializer):
    """Serializer for password change"""
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=8)
    new_password_confirm = serializers.CharField(required=True)
    
    def validate(self, attrs):
        """Validate password confirmation"""
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("New passwords do not match.")
        return attrs
    
    def validate_new_password(self, value):
        """Validate new password strength"""
        try:
            validate_password(value)
        except ValidationError as e:
            raise serializers.ValidationError(e.messages)
        return value

class PasswordResetSerializer(serializers.Serializer):
    """Serializer for password reset request"""
    email = serializers.EmailField(required=True)

class PasswordResetConfirmSerializer(serializers.Serializer):
    """Serializer for password reset confirmation"""
    token = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=8)
    new_password_confirm = serializers.CharField(required=True)
    
    def validate(self, attrs):
        """Validate password confirmation"""
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("New passwords do not match.")
        return attrs
    
    def validate_new_password(self, value):
        """Validate new password strength"""
        try:
            validate_password(value)
        except ValidationError as e:
            raise serializers.ValidationError(e.messages)
        return value

class UserSessionSerializer(serializers.ModelSerializer):
    """Serializer for UserSession model"""
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    cabinet_name = serializers.CharField(source='cabinet.name', read_only=True)
    
    class Meta:
        model = UserSession
        fields = [
            'id', 'user', 'user_name', 'session_key', 'ip_address', 'user_agent',
            'is_active', 'last_activity', 'expires_at', 'cabinet', 'cabinet_name',
            'created_at'
        ]
        read_only_fields = ['id', 'user', 'session_key', 'ip_address', 'user_agent', 'created_at']

class UserListSerializer(serializers.ModelSerializer):
    """Simplified serializer for user lists"""
    cabinet_name = serializers.CharField(source='cabinet.name', read_only=True)
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'full_name', 'role', 'cabinet_name',
            'is_active', 'is_verified', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user information"""
    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'phone_number', 'date_of_birth', 'gender',
            'license_number', 'specialties', 'education', 'experience_years'
        ]
    
    def validate_date_of_birth(self, value):
        """Validate date of birth"""
        from datetime import date
        if value and value > date.today():
            raise serializers.ValidationError("Date of birth cannot be in the future.")
        return value

class EmailAuthTokenSerializer(serializers.Serializer):
    """Custom authentication serializer that accepts email or username"""
    email = serializers.CharField(label="Email or Username")
    password = serializers.CharField(label="Password", style={'input_type': 'password'})

    def validate(self, attrs):
        email_or_username = attrs.get('email')
        password = attrs.get('password')

        if email_or_username and password:
            # Try to authenticate with the provided value (could be email or username)
            user = authenticate(request=self.context.get('request'), username=email_or_username, password=password)
            
            if not user:
                raise serializers.ValidationError('Unable to log in with provided credentials.')
            
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled.')
            
            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError('Must include "email" and "password".')
