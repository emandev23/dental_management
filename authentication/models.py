from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator
from django.utils import timezone
from core.models import Cabinet, TenantModel
import uuid

class User(AbstractUser):
    """
    Custom user model with role-based permissions and cabinet association
    """
    ROLE_CHOICES = [
        ('DENTIST', 'Dentist'),
        ('SECRETARY', 'Secretary'),
        ('ASSISTANT', 'Assistant'),
        ('PATIENT', 'Patient'),
        ('ADMIN', 'Administrator'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Role and permissions
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='PATIENT')
    cabinet = models.ForeignKey(Cabinet, on_delete=models.CASCADE, related_name='users', null=True, blank=True)
    
    # Personal information
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )
    phone_number = models.CharField(validators=[phone_regex], max_length=17, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=[('M', 'Male'), ('F', 'Female'), ('O', 'Other')], blank=True)
    
    # Professional information (for staff)
    license_number = models.CharField(max_length=50, blank=True, help_text="Professional license number")
    specialties = models.JSONField(default=list, help_text="List of specialties")
    education = models.TextField(blank=True, help_text="Educational background")
    experience_years = models.IntegerField(default=0, help_text="Years of experience")
    
    # Security and status
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    failed_login_attempts = models.IntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'authentication_user'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        indexes = [
            models.Index(fields=['role', 'cabinet']),
            models.Index(fields=['email']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.role})"
    
    @property
    def is_staff_member(self):
        """Check if user is a staff member (not a patient)"""
        return self.role in ['DENTIST', 'SECRETARY', 'ASSISTANT', 'ADMIN']
    
    @property
    def is_dentist(self):
        """Check if user is a dentist"""
        return self.role == 'DENTIST'
    
    @property
    def is_secretary(self):
        """Check if user is a secretary"""
        return self.role == 'SECRETARY'
    
    @property
    def is_assistant(self):
        """Check if user is an assistant"""
        return self.role == 'ASSISTANT'
    
    @property
    def is_patient(self):
        """Check if user is a patient"""
        return self.role == 'PATIENT'
    
    @property
    def is_admin(self):
        """Check if user is an administrator"""
        return self.role == 'ADMIN'
    
    def can_access_patients(self):
        """Check if user can access patient records"""
        return self.is_staff_member
    
    def can_manage_appointments(self):
        """Check if user can manage appointments"""
        return self.is_staff_member
    
    def can_manage_treatments(self):
        """Check if user can manage treatments"""
        return self.is_dentist or self.is_admin
    
    def can_manage_billing(self):
        """Check if user can manage billing"""
        return self.is_secretary or self.is_admin
    
    def can_manage_users(self):
        """Check if user can manage other users"""
        return self.is_admin
    
    def lock_account(self, duration_minutes=30):
        """Lock the account for a specified duration"""
        self.locked_until = timezone.now() + timezone.timedelta(minutes=duration_minutes)
        self.save()
    
    def unlock_account(self):
        """Unlock the account"""
        self.locked_until = None
        self.failed_login_attempts = 0
        self.save()
    
    def is_locked(self):
        """Check if the account is currently locked"""
        if self.locked_until and timezone.now() < self.locked_until:
            return True
        return False
    
    def increment_failed_login(self):
        """Increment failed login attempts"""
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= 5:
            self.lock_account()
        self.save()

class UserProfile(TenantModel):
    """
    Extended user profile information
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    
    # Additional personal information
    emergency_contact_name = models.CharField(max_length=100, blank=True)
    emergency_contact_phone = models.CharField(max_length=17, blank=True)
    emergency_contact_relationship = models.CharField(max_length=50, blank=True)
    
    # Address information
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, default='France')
    
    # Preferences
    preferred_language = models.CharField(max_length=10, default='fr')
    communication_preferences = models.JSONField(default=dict, help_text="Communication preferences")
    
    # Medical information (for patients)
    blood_type = models.CharField(max_length=5, blank=True)
    allergies = models.JSONField(default=list, help_text="List of allergies")
    medical_conditions = models.JSONField(default=list, help_text="List of medical conditions")
    medications = models.JSONField(default=list, help_text="Current medications")
    
    class Meta:
        db_table = 'authentication_user_profile'
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
    
    def __str__(self):
        return f"Profile for {self.user.get_full_name()}"

class UserSession(TenantModel):
    """
    Track user sessions for security and audit purposes
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sessions')
    session_key = models.CharField(max_length=40, unique=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    is_active = models.BooleanField(default=True)
    last_activity = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField()
    
    class Meta:
        db_table = 'authentication_user_session'
        verbose_name = 'User Session'
        verbose_name_plural = 'User Sessions'
        indexes = [
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['expires_at']),
        ]
    
    def __str__(self):
        return f"Session for {self.user.username} from {self.ip_address}"
    
    def is_expired(self):
        """Check if the session has expired"""
        return timezone.now() > self.expires_at
