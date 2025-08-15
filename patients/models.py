from django.db import models
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError
from core.models import TenantModel
from authentication.models import User
import uuid

class Patient(TenantModel):
    """
    Patient model for managing patient records
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic information
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient_record', null=True, blank=True)
    patient_number = models.CharField(max_length=20, unique=True, help_text="Internal patient number")
    
    # Personal information
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=[('M', 'Male'), ('F', 'Female'), ('O', 'Other')])
    
    # Contact information
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
    )
    phone_number = models.CharField(validators=[phone_regex], max_length=17)
    email = models.EmailField(blank=True, null=True)
    
    # Address
    address = models.TextField()
    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100, default='France')
    
    # Emergency contact
    emergency_contact_name = models.CharField(max_length=100)
    emergency_contact_phone = models.CharField(validators=[phone_regex], max_length=17)
    emergency_contact_relationship = models.CharField(max_length=50)
    
    # Medical information
    blood_type = models.CharField(max_length=5, blank=True, choices=[
        ('A+', 'A+'), ('A-', 'A-'), ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'), ('O+', 'O+'), ('O-', 'O-')
    ])
    allergies = models.JSONField(default=list, help_text="List of allergies")
    medical_conditions = models.JSONField(default=list, help_text="List of medical conditions")
    current_medications = models.JSONField(default=list, help_text="Current medications")
    
    # Dental information
    dental_insurance_provider = models.CharField(max_length=100, blank=True)
    insurance_policy_number = models.CharField(max_length=50, blank=True)
    insurance_group_number = models.CharField(max_length=50, blank=True)
    insurance_expiry_date = models.DateField(null=True, blank=True)
    
    # Preferences
    preferred_language = models.CharField(max_length=10, default='fr')
    communication_preferences = models.JSONField(default=dict, help_text="Communication preferences")
    
    # Status
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    notes = models.TextField(blank=True, help_text="General notes about the patient")
    
    class Meta:
        db_table = 'patients_patient'
        verbose_name = 'Patient'
        verbose_name_plural = 'Patients'
        indexes = [
            models.Index(fields=['cabinet', 'patient_number']),
            models.Index(fields=['cabinet', 'last_name', 'first_name']),
            models.Index(fields=['cabinet', 'phone_number']),
            models.Index(fields=['cabinet', 'email']),
        ]
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.patient_number})"
    
    def clean(self):
        if not self.first_name or not self.last_name:
            raise ValidationError("First name and last name are required")
        
        if not self.phone_number:
            raise ValidationError("Phone number is required")
    
    def save(self, *args, **kwargs):
        if not self.patient_number:
            # Generate patient number if not provided
            last_patient = Patient.objects.filter(cabinet=self.cabinet).order_by('-patient_number').first()
            if last_patient:
                try:
                    # Handle existing format: P000001, P000002, etc.
                    if last_patient.patient_number.startswith('P'):
                        last_number = int(last_patient.patient_number[1:])
                        self.patient_number = f"P{(last_number + 1):06d}"
                    else:
                        # Handle numeric format: 000001, 000002, etc.
                        last_number = int(last_patient.patient_number)
                        self.patient_number = str(last_number + 1).zfill(6)
                except (ValueError, IndexError):
                    # Fallback: use P000001 format
                    self.patient_number = 'P000001'
            else:
                # First patient in this cabinet
                self.patient_number = 'P000001'
        
        super().save(*args, **kwargs)
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    @property
    def age(self):
        from datetime import date
        today = date.today()
        return today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))

class MedicalHistory(TenantModel):
    """
    Medical history records for patients
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='medical_history')
    
    # Medical information
    diagnosis = models.TextField()
    symptoms = models.JSONField(default=list, help_text="List of symptoms")
    treatment_plan = models.TextField(blank=True)
    medications_prescribed = models.JSONField(default=list, help_text="Medications prescribed")
    
    # Dental specific
    tooth_numbers = models.JSONField(default=list, help_text="Affected tooth numbers")
    procedure_type = models.CharField(max_length=100, blank=True)
    ccam_code = models.CharField(max_length=20, blank=True, help_text="CCAM procedure code")
    
    # Medical professional
    treating_dentist = models.ForeignKey(
        'authentication.User', 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='treated_patients'
    )
    
    # Dates
    consultation_date = models.DateField()
    follow_up_date = models.DateField(null=True, blank=True)
    
    # Notes and status
    notes = models.TextField(blank=True)
    is_resolved = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'patients_medical_history'
        verbose_name = 'Medical History'
        verbose_name_plural = 'Medical History'
        ordering = ['-consultation_date']
        indexes = [
            models.Index(fields=['cabinet', 'patient', 'consultation_date']),
            models.Index(fields=['cabinet', 'treating_dentist']),
        ]
    
    def __str__(self):
        return f"Medical record for {self.patient.full_name} on {self.consultation_date}"

class Insurance(TenantModel):
    """
    Insurance information for patients
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='insurance_records')
    
    # Insurance details
    provider_name = models.CharField(max_length=100)
    policy_number = models.CharField(max_length=50)
    group_number = models.CharField(max_length=50, blank=True)
    policy_holder_name = models.CharField(max_length=100)
    relationship_to_patient = models.CharField(max_length=50)
    
    # Coverage
    coverage_percentage = models.DecimalField(max_digits=5, decimal_places=2, help_text="Coverage percentage")
    annual_deductible = models.DecimalField(max_digits=10, decimal_places=2, help_text="Annual deductible amount")
    annual_maximum = models.DecimalField(max_digits=10, decimal_places=2, help_text="Annual maximum coverage")
    
    # Dates
    effective_date = models.DateField()
    expiry_date = models.DateField()
    
    # Status
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'patients_insurance'
        verbose_name = 'Insurance'
        verbose_name_plural = 'Insurance'
        indexes = [
            models.Index(fields=['cabinet', 'patient', 'is_active']),
            models.Index(fields=['cabinet', 'provider_name']),
        ]
    
    def __str__(self):
        return f"{self.provider_name} - {self.patient.full_name}"
    
    def is_valid(self):
        """Check if insurance is currently valid"""
        from datetime import date
        today = date.today()
        return self.is_active and self.effective_date <= today <= self.expiry_date

class PatientConsent(TenantModel):
    """
    Patient consent records for treatments and procedures
    """
    CONSENT_TYPES = [
        ('TREATMENT', 'Treatment Consent'),
        ('PRIVACY', 'Privacy Policy Consent'),
        ('PHOTO', 'Photo/Video Consent'),
        ('EMERGENCY', 'Emergency Treatment Consent'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='consents')
    
    # Consent details
    consent_type = models.CharField(max_length=20, choices=CONSENT_TYPES)
    consent_text = models.TextField(help_text="Full text of the consent")
    consent_date = models.DateField()
    
    # Patient acknowledgment
    patient_signed = models.BooleanField(default=False)
    signature_date = models.DateField(null=True, blank=True)
    signature_method = models.CharField(max_length=50, blank=True, help_text="How consent was given")
    
    # Witness
    witness_name = models.CharField(max_length=100, blank=True)
    witness_signature = models.BooleanField(default=False)
    
    # Expiry
    expires_on = models.DateField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'patients_patient_consent'
        verbose_name = 'Patient Consent'
        verbose_name_plural = 'Patient Consents'
        indexes = [
            models.Index(fields=['cabinet', 'patient', 'consent_type']),
            models.Index(fields=['cabinet', 'consent_date']),
        ]
    
    def __str__(self):
        return f"{self.get_consent_type_display()} for {self.patient.full_name}"
    
    def is_valid(self):
        """Check if consent is currently valid"""
        from datetime import date
        today = date.today()
        
        if not self.is_active:
            return False
        
        if self.expires_on and today > self.expires_on:
            return False
        
        return True
