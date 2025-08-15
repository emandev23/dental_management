from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from core.models import TenantModel
from authentication.models import User
from patients.models import Patient
from appointments.models import Appointment
import uuid

class CCAMCode(models.Model):
    """
    CCAM (Classification Commune des Actes Médicaux) codes for dental procedures
    This is a shared reference table, not tenant-specific
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=20, unique=True, help_text="CCAM procedure code")
    description = models.TextField(help_text="Description of the procedure")
    category = models.CharField(max_length=100, help_text="Category of the procedure")
    subcategory = models.CharField(max_length=100, blank=True, help_text="Subcategory of the procedure")
    
    # Pricing information
    base_price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Base price for the procedure")
    insurance_coverage = models.DecimalField(max_digits=5, decimal_places=2, default=100, help_text="Insurance coverage percentage")
    
    # Technical details
    duration_minutes = models.IntegerField(help_text="Estimated duration in minutes")
    complexity_level = models.CharField(max_length=20, choices=[
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('VERY_HIGH', 'Very High')
    ], default='MEDIUM')
    
    # Status
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'treatments_ccam_code'
        verbose_name = 'CCAM Code'
        verbose_name_plural = 'CCAM Codes'
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['category', 'subcategory']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.code} - {self.description}"

class TreatmentPlan(TenantModel):
    """
    Treatment plan for patients
    """
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('PROPOSED', 'Proposed'),
        ('APPROVED', 'Approved'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
        ('ON_HOLD', 'On Hold'),
    ]
    
    PRIORITY_CHOICES = [
        ('LOW', 'Low'),
        ('NORMAL', 'Normal'),
        ('HIGH', 'High'),
        ('URGENT', 'Urgent'),
        ('EMERGENCY', 'Emergency'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic information
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='treatment_plans')
    dentist = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='created_treatment_plans',
        limit_choices_to={'role__in': ['DENTIST', 'ADMIN']}
    )
    
    # Plan details
    title = models.CharField(max_length=200, help_text="Title of the treatment plan")
    description = models.TextField(help_text="Description of the treatment plan")
    diagnosis = models.TextField(help_text="Diagnosis and reasoning")
    
    # Status and priority
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='NORMAL')
    
    # Dates
    created_date = models.DateField(auto_now_add=True)
    proposed_start_date = models.DateField(null=True, blank=True)
    estimated_completion_date = models.DateField(null=True, blank=True)
    actual_completion_date = models.DateField(null=True, blank=True)
    
    # Financial information
    estimated_total_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    insurance_coverage = models.DecimalField(max_digits=5, decimal_places=2, default=100, help_text="Insurance coverage percentage")
    patient_responsibility = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Notes and status
    notes = models.TextField(blank=True, help_text="Additional notes")
    is_approved_by_patient = models.BooleanField(default=False)
    approval_date = models.DateField(null=True, blank=True)
    
    class Meta:
        db_table = 'treatments_treatment_plan'
        verbose_name = 'Treatment Plan'
        verbose_name_plural = 'Treatment Plans'
        ordering = ['-created_date']
        indexes = [
            models.Index(fields=['cabinet', 'patient', 'status']),
            models.Index(fields=['cabinet', 'dentist', 'status']),
            models.Index(fields=['cabinet', 'priority', 'status']),
        ]
    
    def __str__(self):
        return f"{self.title} for {self.patient.full_name}"
    
    def calculate_total_cost(self):
        """Calculate total cost from all procedures"""
        total = sum(procedure.estimated_cost for procedure in self.procedures.all() if procedure.estimated_cost)
        self.estimated_total_cost = total
        if self.insurance_coverage:
            self.patient_responsibility = total * (100 - self.insurance_coverage) / 100
        self.save()
        return total
    
    def get_progress_percentage(self):
        """Calculate completion percentage"""
        total_procedures = self.procedures.count()
        if total_procedures == 0:
            return 0
        
        completed_procedures = self.procedures.filter(status='COMPLETED').count()
        return (completed_procedures / total_procedures) * 100

class TreatmentProcedure(TenantModel):
    """
    Individual procedures within a treatment plan
    """
    STATUS_CHOICES = [
        ('PLANNED', 'Planned'),
        ('SCHEDULED', 'Scheduled'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
        ('ON_HOLD', 'On Hold'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic information
    treatment_plan = models.ForeignKey(TreatmentPlan, on_delete=models.CASCADE, related_name='procedures')
    ccam_code = models.ForeignKey(CCAMCode, on_delete=models.PROTECT, related_name='procedures')
    
    # Procedure details
    name = models.CharField(max_length=200, help_text="Name of the procedure")
    description = models.TextField(help_text="Detailed description of the procedure")
    
    # Dental specific
    tooth_numbers = models.JSONField(default=list, help_text="Affected tooth numbers")
    quadrant = models.CharField(max_length=20, blank=True, choices=[
        ('UPPER_RIGHT', 'Upper Right'),
        ('UPPER_LEFT', 'Upper Left'),
        ('LOWER_RIGHT', 'Lower Right'),
        ('LOWER_LEFT', 'Lower Left'),
    ])
    
    # Status and scheduling
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PLANNED')
    sequence_order = models.IntegerField(help_text="Order in which procedures should be performed")
    
    # Dates
    planned_date = models.DateField(null=True, blank=True)
    scheduled_date = models.DateField(null=True, blank=True)
    completed_date = models.DateField(null=True, blank=True)
    
    # Financial information
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    actual_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Medical details
    anesthesia_type = models.CharField(max_length=50, blank=True, help_text="Type of anesthesia required")
    medications_required = models.JSONField(default=list, help_text="Medications required for the procedure")
    contraindications = models.JSONField(default=list, help_text="Contraindications for the procedure")
    
    # Notes and documentation
    notes = models.TextField(blank=True, help_text="Procedure-specific notes")
    post_procedure_instructions = models.TextField(blank=True, help_text="Instructions for after the procedure")
    
    class Meta:
        db_table = 'treatments_treatment_procedure'
        verbose_name = 'Treatment Procedure'
        verbose_name_plural = 'Treatment Procedures'
        ordering = ['treatment_plan', 'sequence_order']
        indexes = [
            models.Index(fields=['cabinet', 'treatment_plan', 'sequence_order']),
            models.Index(fields=['cabinet', 'status', 'planned_date']),
            models.Index(fields=['cabinet', 'ccam_code']),
        ]
    
    def __str__(self):
        return f"{self.name} - {self.treatment_plan.title}"
    
    def clean(self):
        if self.sequence_order <= 0:
            raise ValidationError("Sequence order must be positive")
    
    def save(self, *args, **kwargs):
        # Set estimated cost from CCAM code if not provided
        if not self.estimated_cost and self.ccam_code:
            self.estimated_cost = self.ccam_code.base_price
        
        super().save(*args, **kwargs)
        
        # Update treatment plan total cost
        self.treatment_plan.calculate_total_cost()

class TreatmentSession(TenantModel):
    """
    Individual treatment sessions for procedures
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic information
    procedure = models.ForeignKey(TreatmentProcedure, on_delete=models.CASCADE, related_name='sessions')
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, related_name='treatment_sessions', null=True, blank=True)
    dentist = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='treatment_sessions',
        limit_choices_to={'role__in': ['DENTIST', 'ADMIN']}
    )
    
    # Session details
    session_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    duration_minutes = models.IntegerField(help_text="Actual duration in minutes")
    
    # Progress
    progress_notes = models.TextField(help_text="Notes about the session progress")
    complications = models.TextField(blank=True, help_text="Any complications encountered")
    next_steps = models.TextField(blank=True, help_text="Next steps or follow-up required")
    
    # Materials and equipment
    materials_used = models.JSONField(default=list, help_text="Materials used during the session")
    equipment_used = models.JSONField(default=list, help_text="Equipment used during the session")
    
    # Patient response
    patient_response = models.CharField(max_length=50, blank=True, choices=[
        ('EXCELLENT', 'Excellent'),
        ('GOOD', 'Good'),
        ('FAIR', 'Fair'),
        ('POOR', 'Poor'),
    ])
    patient_feedback = models.TextField(blank=True, help_text="Patient feedback about the session")
    
    # Status
    is_completed = models.BooleanField(default=False)
    completion_notes = models.TextField(blank=True, help_text="Notes upon completion")
    
    class Meta:
        db_table = 'treatments_treatment_session'
        verbose_name = 'Treatment Session'
        verbose_name_plural = 'Treatment Sessions'
        ordering = ['-session_date', '-start_time']
        indexes = [
            models.Index(fields=['cabinet', 'procedure', 'session_date']),
            models.Index(fields=['cabinet', 'dentist', 'session_date']),
            models.Index(fields=['cabinet', 'is_completed']),
        ]
    
    def __str__(self):
        return f"Session for {self.procedure.name} on {self.session_date}"
    
    def clean(self):
        if self.start_time >= self.end_time:
            raise ValidationError("Start time must be before end time")
        
        if self.duration_minutes <= 0:
            raise ValidationError("Duration must be positive")
    
    def save(self, *args, **kwargs):
        # Calculate duration if not provided
        if not self.duration_minutes:
            from datetime import datetime
            start_dt = datetime.combine(self.session_date, self.start_time)
            end_dt = datetime.combine(self.session_date, self.end_time)
            duration = end_dt - start_dt
            self.duration_minutes = int(duration.total_seconds() / 60)
        
        super().save(*args, **kwargs)
        
        # Update procedure status if session is completed
        if self.is_completed and self.procedure.status != 'COMPLETED':
            # Check if all sessions for this procedure are completed
            all_sessions = self.procedure.sessions.all()
            if all_sessions.count() > 0 and all(session.is_completed for session in all_sessions):
                self.procedure.status = 'COMPLETED'
                self.procedure.completed_date = self.session_date
                self.procedure.save()

class Prescription(TenantModel):
    """
    Prescriptions for medications
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic information
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='prescriptions')
    dentist = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='prescriptions',
        limit_choices_to={'role__in': ['DENTIST', 'ADMIN']}
    )
    treatment_procedure = models.ForeignKey(TreatmentProcedure, on_delete=models.CASCADE, related_name='prescriptions', null=True, blank=True)
    
    # Prescription details
    prescription_date = models.DateField(auto_now_add=True)
    expiry_date = models.DateField(help_text="When the prescription expires")
    
    # Medications
    medications = models.JSONField(help_text="List of prescribed medications with dosages")
    instructions = models.TextField(help_text="Instructions for taking medications")
    warnings = models.TextField(blank=True, help_text="Warnings and precautions")
    
    # Status
    is_active = models.BooleanField(default=True)
    is_dispensed = models.BooleanField(default=False)
    dispensed_date = models.DateField(null=True, blank=True)
    
    # Notes
    notes = models.TextField(blank=True, help_text="Additional notes")
    
    class Meta:
        db_table = 'treatments_prescription'
        verbose_name = 'Prescription'
        verbose_name_plural = 'Prescriptions'
        ordering = ['-prescription_date']
        indexes = [
            models.Index(fields=['cabinet', 'patient', 'prescription_date']),
            models.Index(fields=['cabinet', 'dentist', 'prescription_date']),
            models.Index(fields=['cabinet', 'is_active']),
        ]
    
    def __str__(self):
        return f"Prescription for {self.patient.full_name} on {self.prescription_date}"
    
    def is_expired(self):
        """Check if prescription has expired"""
        from datetime import date
        today = date.today()
        return today > self.expiry_date
