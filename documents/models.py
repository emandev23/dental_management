from django.db import models
from django.core.exceptions import ValidationError
from django.core.files.storage import default_storage
from django.utils import timezone
from core.models import TenantModel
from authentication.models import User
from patients.models import Patient
from treatments.models import TreatmentProcedure
import uuid
import os

def patient_document_path(instance, filename):
    """Generate file path for patient documents"""
    return f'patients/{instance.patient.id}/{instance.document_type}/{filename}'

def treatment_document_path(instance, filename):
    """Generate file path for treatment documents"""
    return f'treatments/{instance.treatment_procedure.id}/{instance.document_type}/{filename}'

class DocumentType(models.Model):
    """
    Document types for categorization
    This is a shared reference table, not tenant-specific
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic information
    name = models.CharField(max_length=100, unique=True, help_text="Name of the document type")
    code = models.CharField(max_length=20, unique=True, help_text="Short code for the document type")
    description = models.TextField(help_text="Description of the document type")
    
    # Categorization
    category = models.CharField(max_length=50, choices=[
        ('MEDICAL', 'Medical'),
        ('ADMINISTRATIVE', 'Administrative'),
        ('FINANCIAL', 'Financial'),
        ('LEGAL', 'Legal'),
        ('IMAGING', 'Imaging'),
        ('OTHER', 'Other'),
    ])
    
    # Requirements
    is_required = models.BooleanField(default=False, help_text="Is this document type required")
    retention_years = models.IntegerField(default=10, help_text="How long to retain this document type")
    
    # File restrictions
    allowed_extensions = models.JSONField(default=list, help_text="Allowed file extensions")
    max_file_size_mb = models.IntegerField(default=10, help_text="Maximum file size in MB")
    
    # Status
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'documents_document_type'
        verbose_name = 'Document Type'
        verbose_name_plural = 'Document Types'
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['category', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.code})"
    
    def clean(self):
        if not self.name or not self.code:
            raise ValidationError("Name and code are required")
        
        if self.max_file_size_mb <= 0:
            raise ValidationError("Maximum file size must be positive")
    
    def get_allowed_extensions_display(self):
        """Get display string for allowed extensions"""
        return ', '.join(self.allowed_extensions) if self.allowed_extensions else 'All'

class PatientDocument(TenantModel):
    """
    Documents associated with patients
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic information
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='documents')
    document_type = models.ForeignKey(DocumentType, on_delete=models.PROTECT, related_name='patient_documents')
    
    # File information
    file = models.FileField(upload_to=patient_document_path, help_text="Document file")
    original_filename = models.CharField(max_length=255, help_text="Original filename")
    file_size = models.BigIntegerField(help_text="File size in bytes")
    file_extension = models.CharField(max_length=20, help_text="File extension")
    
    # Metadata
    title = models.CharField(max_length=200, help_text="Document title")
    description = models.TextField(blank=True, help_text="Document description")
    tags = models.JSONField(default=list, help_text="Tags for categorization")
    
    # Dates
    document_date = models.DateField(help_text="Date of the document")
    uploaded_date = models.DateTimeField(auto_now_add=True)
    expiry_date = models.DateField(null=True, blank=True, help_text="When this document expires")
    
    # Status and access
    is_verified = models.BooleanField(default=False, help_text="Has this document been verified")
    is_public = models.BooleanField(default=False, help_text="Is this document visible to patients")
    access_level = models.CharField(max_length=20, choices=[
        ('PUBLIC', 'Public'),
        ('STAFF', 'Staff Only'),
        ('DENTIST', 'Dentist Only'),
        ('ADMIN', 'Admin Only'),
    ], default='STAFF')
    
    # Upload information
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='uploaded_patient_documents')
    
    # Notes
    notes = models.TextField(blank=True, help_text="Additional notes about the document")
    
    class Meta:
        db_table = 'documents_patient_document'
        verbose_name = 'Patient Document'
        verbose_name_plural = 'Patient Documents'
        ordering = ['-uploaded_date']
        indexes = [
            models.Index(fields=['cabinet', 'patient', 'document_type']),
            models.Index(fields=['cabinet', 'document_type', 'document_date']),
            models.Index(fields=['cabinet', 'is_verified', 'uploaded_date']),
            models.Index(fields=['cabinet', 'access_level']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.patient.full_name}"
    
    def clean(self):
        if self.document_date > timezone.now().date():
            raise ValidationError("Document date cannot be in the future")
        
        if self.expiry_date and self.expiry_date <= self.document_date:
            raise ValidationError("Expiry date must be after document date")
    
    def save(self, *args, **kwargs):
        if self.file:
            # Set file information
            self.original_filename = os.path.basename(self.file.name)
            self.file_size = self.file.size
            self.file_extension = os.path.splitext(self.original_filename)[1].lower()
            
            # Validate file extension
            if self.document_type.allowed_extensions:
                if self.file_extension not in self.document_type.allowed_extensions:
                    raise ValidationError(f"File extension {self.file_extension} not allowed for this document type")
            
            # Validate file size
            max_size_bytes = self.document_type.max_file_size_mb * 1024 * 1024
            if self.file_size > max_size_bytes:
                raise ValidationError(f"File size exceeds maximum allowed size of {self.document_type.max_file_size_mb}MB")
        
        super().save(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        # Delete the file from storage
        if self.file:
            default_storage.delete(self.file.name)
        super().delete(*args, **kwargs)
    
    @property
    def is_expired(self):
        """Check if document has expired"""
        if not self.expiry_date:
            return False
        return timezone.now().date() > self.expiry_date
    
    @property
    def file_size_mb(self):
        """Get file size in MB"""
        return round(self.file_size / (1024 * 1024), 2)
    
    def can_access(self, user):
        """Check if user can access this document"""
        if self.is_public:
            return True
        
        if user.is_admin:
            return True
        
        if self.access_level == 'STAFF' and user.is_staff_member:
            return True
        
        if self.access_level == 'DENTIST' and user.is_dentist:
            return True
        
        return False

class TreatmentDocument(TenantModel):
    """
    Documents associated with treatment procedures
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic information
    treatment_procedure = models.ForeignKey(TreatmentProcedure, on_delete=models.CASCADE, related_name='documents')
    document_type = models.ForeignKey(DocumentType, on_delete=models.PROTECT, related_name='treatment_documents')
    
    # File information
    file = models.FileField(upload_to=treatment_document_path, help_text="Document file")
    original_filename = models.CharField(max_length=255, help_text="Original filename")
    file_size = models.BigIntegerField(help_text="File size in bytes")
    file_extension = models.CharField(max_length=20, help_text="File extension")
    
    # Metadata
    title = models.CharField(max_length=200, help_text="Document title")
    description = models.TextField(blank=True, help_text="Document description")
    
    # Treatment specific
    session_date = models.DateField(null=True, blank=True, help_text="Date of the treatment session")
    tooth_numbers = models.JSONField(default=list, help_text="Related tooth numbers")
    
    # Dates
    document_date = models.DateField(help_text="Date of the document")
    uploaded_date = models.DateTimeField(auto_now_add=True)
    
    # Status and access
    is_verified = models.BooleanField(default=False, help_text="Has this document been verified")
    access_level = models.CharField(max_length=20, choices=[
        ('STAFF', 'Staff Only'),
        ('DENTIST', 'Dentist Only'),
        ('ADMIN', 'Admin Only'),
    ], default='STAFF')
    
    # Upload information
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='uploaded_treatment_documents')
    
    # Notes
    notes = models.TextField(blank=True, help_text="Additional notes about the document")
    
    class Meta:
        db_table = 'documents_treatment_document'
        verbose_name = 'Treatment Document'
        verbose_name_plural = 'Treatment Documents'
        ordering = ['-uploaded_date']
        indexes = [
            models.Index(fields=['cabinet', 'treatment_procedure', 'document_type']),
            models.Index(fields=['cabinet', 'document_type', 'document_date']),
            models.Index(fields=['cabinet', 'is_verified']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.treatment_procedure.name}"
    
    def clean(self):
        if self.document_date > timezone.now().date():
            raise ValidationError("Document date cannot be in the future")
    
    def save(self, *args, **kwargs):
        if self.file:
            # Set file information
            self.original_filename = os.path.basename(self.file.name)
            self.file_size = self.file.size
            self.file_extension = os.path.splitext(self.original_filename)[1].lower()
            
            # Validate file extension
            if self.document_type.allowed_extensions:
                if self.file_extension not in self.document_type.allowed_extensions:
                    raise ValidationError(f"File extension {self.file_extension} not allowed for this document type")
            
            # Validate file size
            max_size_bytes = self.document_type.max_file_size_mb * 1024 * 1024
            if self.file_size > max_size_bytes:
                raise ValidationError(f"File size exceeds maximum allowed size of {self.document_type.max_file_size_mb}MB")
        
        super().save(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        # Delete the file from storage
        if self.file:
            default_storage.delete(self.file.name)
        super().delete(*args, **kwargs)
    
    @property
    def file_size_mb(self):
        """Get file size in MB"""
        return round(self.file_size / (1024 * 1024), 2)
    
    def can_access(self, user):
        """Check if user can access this document"""
        if user.is_admin:
            return True
        
        if self.access_level == 'STAFF' and user.is_staff_member:
            return True
        
        if self.access_level == 'DENTIST' and user.is_dentist:
            return True
        
        return False

class DocumentConsent(TenantModel):
    """
    Document consent records for patients
    """
    CONSENT_TYPES = [
        ('DOCUMENT_ACCESS', 'Document Access Consent'),
        ('SHARING', 'Information Sharing Consent'),
        ('RESEARCH', 'Research Use Consent'),
        ('MARKETING', 'Marketing Communications Consent'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic information
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='document_consents')
    consent_type = models.CharField(max_length=20, choices=CONSENT_TYPES)
    
    # Consent details
    consent_text = models.TextField(help_text="Full text of the consent")
    consent_date = models.DateField(auto_now_add=True)
    
    # Patient acknowledgment
    patient_signed = models.BooleanField(default=False)
    signature_date = models.DateField(null=True, blank=True)
    signature_method = models.CharField(max_length=50, blank=True, help_text="How consent was given")
    
    # Scope
    scope_description = models.TextField(help_text="Description of what the consent covers")
    third_parties = models.JSONField(default=list, help_text="List of third parties covered by consent")
    
    # Expiry
    expires_on = models.DateField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True, help_text="Additional notes")
    
    class Meta:
        db_table = 'documents_document_consent'
        verbose_name = 'Document Consent'
        verbose_name_plural = 'Document Consents'
        indexes = [
            models.Index(fields=['cabinet', 'patient', 'consent_type']),
            models.Index(fields=['cabinet', 'consent_date']),
        ]
    
    def __str__(self):
        return f"{self.get_consent_type_display()} for {self.patient.full_name}"
    
    def is_valid(self):
        """Check if consent is currently valid"""
        if not self.is_active:
            return False
        
        if self.expires_on and timezone.now().date() > self.expires_on:
            return False
        
        return True

class DocumentAuditLog(TenantModel):
    """
    Audit log for document access and modifications
    """
    ACTION_CHOICES = [
        ('VIEW', 'View'),
        ('DOWNLOAD', 'Download'),
        ('UPLOAD', 'Upload'),
        ('MODIFY', 'Modify'),
        ('DELETE', 'Delete'),
        ('SHARE', 'Share'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Document reference
    document_type = models.CharField(max_length=50, help_text="Type of document accessed")
    document_id = models.CharField(max_length=100, help_text="ID of the document")
    document_title = models.CharField(max_length=200, help_text="Title of the document")
    
    # Action details
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='document_audit_logs')
    
    # Access details
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    access_timestamp = models.DateTimeField(auto_now_add=True)
    
    # Additional information
    details = models.JSONField(default=dict, help_text="Additional details about the action")
    
    class Meta:
        db_table = 'documents_document_audit_log'
        verbose_name = 'Document Audit Log'
        verbose_name_plural = 'Document Audit Logs'
        ordering = ['-access_timestamp']
        indexes = [
            models.Index(fields=['cabinet', 'document_type', 'access_timestamp']),
            models.Index(fields=['cabinet', 'user', 'access_timestamp']),
            models.Index(fields=['cabinet', 'action', 'access_timestamp']),
        ]
    
    def __str__(self):
        return f"{self.action} on {self.document_title} by {self.user} at {self.access_timestamp}"
