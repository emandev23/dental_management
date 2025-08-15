from rest_framework import serializers
from .models import Cabinet, SystemSettings

class CabinetSerializer(serializers.ModelSerializer):
    """Serializer for Cabinet model"""
    
    class Meta:
        model = Cabinet
        fields = [
            'id', 'name', 'slug', 'address', 'city', 'postal_code', 'country',
            'phone', 'email', 'website', 'specialties', 'business_hours',
            'timezone', 'currency', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at']
    
    def validate_name(self, value):
        """Validate cabinet name uniqueness"""
        if Cabinet.objects.filter(name=value).exists():
            raise serializers.ValidationError("A cabinet with this name already exists.")
        return value
    
    def validate_slug(self, value):
        """Validate cabinet slug uniqueness"""
        if Cabinet.objects.filter(slug=value).exists():
            raise serializers.ValidationError("A cabinet with this slug already exists.")
        return value

class CabinetListSerializer(serializers.ModelSerializer):
    """Simplified serializer for cabinet lists"""
    
    class Meta:
        model = Cabinet
        fields = ['id', 'name', 'city', 'country', 'phone', 'email', 'is_active']

class SystemSettingsSerializer(serializers.ModelSerializer):
    """Serializer for SystemSettings model"""
    cabinet_name = serializers.CharField(source='cabinet.name', read_only=True)
    
    class Meta:
        model = SystemSettings
        fields = [
            'id', 'cabinet', 'cabinet_name', 'appointment_duration_default',
            'appointment_reminder_hours', 'email_notifications', 'sms_notifications',
            'session_timeout', 'max_login_attempts', 'data_retention_years',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'cabinet', 'created_at', 'updated_at']
    
    def validate_appointment_duration_default(self, value):
        """Validate appointment duration"""
        if value <= 0:
            raise serializers.ValidationError("Appointment duration must be positive.")
        if value > 480:  # 8 hours
            raise serializers.ValidationError("Appointment duration cannot exceed 8 hours.")
        return value
    
    def validate_appointment_reminder_hours(self, value):
        """Validate reminder hours"""
        if value < 0:
            raise serializers.ValidationError("Reminder hours cannot be negative.")
        if value > 168:  # 1 week
            raise serializers.ValidationError("Reminder hours cannot exceed 1 week.")
        return value
    
    def validate_session_timeout(self, value):
        """Validate session timeout"""
        if value <= 0:
            raise serializers.ValidationError("Session timeout must be positive.")
        if value > 1440:  # 24 hours
            raise serializers.ValidationError("Session timeout cannot exceed 24 hours.")
        return value
    
    def validate_max_login_attempts(self, value):
        """Validate max login attempts"""
        if value <= 0:
            raise serializers.ValidationError("Max login attempts must be positive.")
        if value > 20:
            raise serializers.ValidationError("Max login attempts cannot exceed 20.")
        return value
    
    def validate_data_retention_years(self, value):
        """Validate data retention years"""
        if value <= 0:
            raise serializers.ValidationError("Data retention years must be positive.")
        if value > 100:
            raise serializers.ValidationError("Data retention years cannot exceed 100.")
        return value

class CabinetDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for Cabinet model with system settings"""
    system_settings = SystemSettingsSerializer(read_only=True)
    
    class Meta:
        model = Cabinet
        fields = [
            'id', 'name', 'slug', 'address', 'city', 'postal_code', 'country',
            'phone', 'email', 'website', 'specialties', 'business_hours',
            'timezone', 'currency', 'is_active', 'created_at', 'updated_at',
            'system_settings'
        ]
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at', 'system_settings']
