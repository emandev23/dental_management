from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
import uuid

class Cabinet(models.Model):
    """
    Multi-tenant cabinet (dental practice) model
    Each cabinet operates in isolation with its own data
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, unique=True)
    slug = models.SlugField(max_length=200, unique=True)
    address = models.TextField()
    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100, default='France')
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    website = models.URLField(blank=True, null=True)
    
    # Specialties
    specialties = models.JSONField(default=list, help_text="List of dental specialties")
    
    # Business hours
    business_hours = models.JSONField(default=dict, help_text="Business hours for each day")
    
    # Settings
    timezone = models.CharField(max_length=50, default='Europe/Paris')
    currency = models.CharField(max_length=3, default='EUR')
    
    # Status
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'core_cabinet'
        verbose_name = 'Cabinet'
        verbose_name_plural = 'Cabinets'
    
    def __str__(self):
        return self.name
    
    def clean(self):
        if not self.name:
            raise ValidationError("Cabinet name is required")
        if not self.slug:
            raise ValidationError("Cabinet slug is required")
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self.name.lower().replace(' ', '-')
        super().save(*args, **kwargs)

class TenantModel(models.Model):
    """
    Abstract base model for all tenant-specific models
    Ensures data isolation between cabinets
    """
    cabinet = models.ForeignKey(Cabinet, on_delete=models.CASCADE, related_name='%(class)s_cabinet')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True
        indexes = [
            models.Index(fields=['cabinet', 'created_at']),
        ]

class AuditLog(models.Model):
    """
    Audit log for tracking all changes to sensitive data
    """
    ACTION_CHOICES = [
        ('CREATE', 'Create'),
        ('UPDATE', 'Update'),
        ('DELETE', 'Delete'),
        ('VIEW', 'View'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    cabinet = models.ForeignKey(Cabinet, on_delete=models.CASCADE, related_name='audit_logs')
    user = models.ForeignKey('authentication.User', on_delete=models.SET_NULL, null=True, related_name='audit_logs')
    action = models.CharField(max_length=10, choices=ACTION_CHOICES)
    model_name = models.CharField(max_length=100)
    object_id = models.CharField(max_length=100)
    object_repr = models.TextField()
    changes = models.JSONField(default=dict, help_text="Changes made to the object")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'core_audit_log'
        verbose_name = 'Audit Log'
        verbose_name_plural = 'Audit Logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['cabinet', 'timestamp']),
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['action', 'timestamp']),
        ]
    
    def __str__(self):
        user_str = str(self.user) if self.user else "Unknown User"
        return f"{self.action} on {self.model_name} by {user_str} at {self.timestamp}"

class SystemSettings(models.Model):
    """
    System-wide settings that can be configured per cabinet
    """
    cabinet = models.OneToOneField(Cabinet, on_delete=models.CASCADE, related_name='system_settings')
    
    # Appointment settings
    appointment_duration_default = models.IntegerField(default=30, help_text="Default appointment duration in minutes")
    appointment_reminder_hours = models.IntegerField(default=24, help_text="Hours before appointment to send reminder")
    
    # Notification settings
    email_notifications = models.BooleanField(default=True)
    sms_notifications = models.BooleanField(default=False)
    
    # Security settings
    session_timeout = models.IntegerField(default=480, help_text="Session timeout in minutes")
    max_login_attempts = models.IntegerField(default=5, help_text="Maximum login attempts before lockout")
    
    # Data retention
    data_retention_years = models.IntegerField(default=10, help_text="Years to retain patient data")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'core_system_settings'
        verbose_name = 'System Settings'
        verbose_name_plural = 'System Settings'
    
    def __str__(self):
        return f"Settings for {self.cabinet.name}"
