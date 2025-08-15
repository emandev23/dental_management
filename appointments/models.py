from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from core.models import TenantModel
from authentication.models import User
from patients.models import Patient
import uuid

class TimeSlot(TenantModel):
    """
    Available time slots for appointments
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Time slot details
    start_time = models.TimeField()
    end_time = models.TimeField()
    duration_minutes = models.IntegerField(help_text="Duration in minutes")
    
    # Availability
    is_available = models.BooleanField(default=True)
    is_recurring = models.BooleanField(default=False, help_text="Is this a recurring time slot")
    
    # Recurring pattern (if applicable)
    recurring_days = models.JSONField(default=list, help_text="Days of week for recurring slots")
    recurring_start_date = models.DateField(null=True, blank=True)
    recurring_end_date = models.DateField(null=True, blank=True)
    
    # Assignment
    assigned_dentist = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='assigned_time_slots',
        limit_choices_to={'role__in': ['DENTIST', 'ADMIN']}
    )
    
    # Notes
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'appointments_time_slot'
        verbose_name = 'Time Slot'
        verbose_name_plural = 'Time Slots'
        indexes = [
            models.Index(fields=['cabinet', 'assigned_dentist', 'start_time']),
            models.Index(fields=['cabinet', 'is_available']),
        ]
    
    def __str__(self):
        return f"{self.start_time} - {self.end_time} ({self.assigned_dentist.get_full_name()})"
    
    def clean(self):
        if self.start_time >= self.end_time:
            raise ValidationError("Start time must be before end time")
        
        if self.duration_minutes <= 0:
            raise ValidationError("Duration must be positive")
    
    def is_available_for_date(self, date):
        """Check if this time slot is available for a specific date"""
        if not self.is_available:
            return False
        
        if self.is_recurring:
            # Check if date falls within recurring pattern
            if self.recurring_start_date and date < self.recurring_start_date:
                return False
            if self.recurring_end_date and date > self.recurring_end_date:
                return False
            
            # Check if day of week matches recurring pattern
            day_of_week = date.strftime('%A').upper()
            return day_of_week in self.recurring_days
        
        return True

class Appointment(TenantModel):
    """
    Appointment model for scheduling patient visits
    """
    STATUS_CHOICES = [
        ('SCHEDULED', 'Scheduled'),
        ('CONFIRMED', 'Confirmed'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
        ('NO_SHOW', 'No Show'),
        ('RESCHEDULED', 'Rescheduled'),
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
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    dentist = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='appointments',
        limit_choices_to={'role__in': ['DENTIST', 'ADMIN']}
    )
    
    # Scheduling
    appointment_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    duration_minutes = models.IntegerField(help_text="Duration in minutes")
    
    # Type and priority
    appointment_type = models.CharField(max_length=100, help_text="Type of appointment")
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='NORMAL')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='SCHEDULED')
    
    # Description
    reason = models.TextField(help_text="Reason for appointment")
    symptoms = models.JSONField(default=list, help_text="Patient symptoms")
    notes = models.TextField(blank=True, help_text="Additional notes")
    
    # Insurance and billing
    insurance_verified = models.BooleanField(default=False)
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Reminders
    reminder_sent = models.BooleanField(default=False)
    reminder_sent_at = models.DateTimeField(null=True, blank=True)
    
    # Cancellation
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancellation_reason = models.TextField(blank=True)
    cancelled_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='cancelled_appointments'
    )
    
    # Rescheduling
    rescheduled_from = models.ForeignKey(
        'self', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='rescheduled_to'
    )
    
    class Meta:
        db_table = 'appointments_appointment'
        verbose_name = 'Appointment'
        verbose_name_plural = 'Appointments'
        ordering = ['appointment_date', 'start_time']
        indexes = [
            models.Index(fields=['cabinet', 'patient', 'appointment_date']),
            models.Index(fields=['cabinet', 'dentist', 'appointment_date']),
            models.Index(fields=['cabinet', 'status', 'appointment_date']),
            models.Index(fields=['cabinet', 'priority', 'appointment_date']),
        ]
    
    def __str__(self):
        return f"{self.patient.full_name} - {self.appointment_date} {self.start_time}"
    
    def clean(self):
        if self.start_time >= self.end_time:
            raise ValidationError("Start time must be before end time")
        
        if self.duration_minutes <= 0:
            raise ValidationError("Duration must be positive")
        
        if self.appointment_date < timezone.now().date():
            raise ValidationError("Appointment date cannot be in the past")
    
    def save(self, *args, **kwargs):
        # Calculate duration if not provided
        if not self.duration_minutes:
            from datetime import datetime
            start_dt = datetime.combine(self.appointment_date, self.start_time)
            end_dt = datetime.combine(self.appointment_date, self.end_time)
            duration = end_dt - start_dt
            self.duration_minutes = int(duration.total_seconds() / 60)
        
        super().save(*args, **kwargs)
    
    @property
    def is_overdue(self):
        """Check if appointment is overdue"""
        now = timezone.now()
        appointment_datetime = timezone.make_aware(
            timezone.datetime.combine(self.appointment_date, self.end_time)
        )
        return now > appointment_datetime and self.status == 'SCHEDULED'
    
    @property
    def is_today(self):
        """Check if appointment is today"""
        return self.appointment_date == timezone.now().date()
    
    def cancel(self, user, reason=""):
        """Cancel the appointment"""
        self.status = 'CANCELLED'
        self.cancelled_at = timezone.now()
        self.cancelled_by = user
        self.cancellation_reason = reason
        self.save()
    
    def reschedule(self, new_date, new_start_time, new_end_time):
        """Reschedule the appointment"""
        self.status = 'RESCHEDULED'
        self.save()
        
        # Create new appointment
        new_appointment = Appointment.objects.create(
            cabinet=self.cabinet,
            patient=self.patient,
            dentist=self.dentist,
            appointment_date=new_date,
            start_time=new_start_time,
            end_time=new_end_time,
            appointment_type=self.appointment_type,
            priority=self.priority,
            reason=self.reason,
            symptoms=self.symptoms,
            notes=self.notes,
            rescheduled_from=self
        )
        
        return new_appointment

class AppointmentReminder(TenantModel):
    """
    Track appointment reminders sent to patients
    """
    REMINDER_TYPES = [
        ('SMS', 'SMS'),
        ('EMAIL', 'Email'),
        ('PUSH', 'Push Notification'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, related_name='reminders')
    
    # Reminder details
    reminder_type = models.CharField(max_length=20, choices=REMINDER_TYPES)
    scheduled_for = models.DateTimeField(help_text="When the reminder should be sent")
    sent_at = models.DateTimeField(null=True, blank=True)
    
    # Status
    is_sent = models.BooleanField(default=False)
    is_delivered = models.BooleanField(default=False)
    delivery_status = models.CharField(max_length=50, blank=True, help_text="Delivery status message")
    
    # Content
    message_content = models.TextField(help_text="Content of the reminder message")
    recipient = models.CharField(max_length=100, help_text="Recipient (phone/email)")
    
    class Meta:
        db_table = 'appointments_appointment_reminder'
        verbose_name = 'Appointment Reminder'
        verbose_name_plural = 'Appointment Reminders'
        indexes = [
            models.Index(fields=['cabinet', 'appointment', 'scheduled_for']),
            models.Index(fields=['cabinet', 'is_sent', 'scheduled_for']),
        ]
    
    def __str__(self):
        return f"{self.reminder_type} reminder for {self.appointment} at {self.scheduled_for}"
    
    def mark_sent(self, delivery_status=""):
        """Mark the reminder as sent"""
        self.is_sent = True
        self.sent_at = timezone.now()
        self.delivery_status = delivery_status
        self.save()
    
    def mark_delivered(self):
        """Mark the reminder as delivered"""
        self.is_delivered = True
        self.save()

class WaitingList(TenantModel):
    """
    Waiting list for patients who want to be notified of cancellations
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='waiting_list_entries')
    
    # Preferences
    preferred_dates = models.JSONField(default=list, help_text="Preferred dates")
    preferred_times = models.JSONField(default=list, help_text="Preferred time ranges")
    preferred_dentist = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='waiting_list_patients',
        limit_choices_to={'role__in': ['DENTIST', 'ADMIN']}
    )
    
    # Urgency
    urgency_level = models.CharField(max_length=20, choices=Appointment.PRIORITY_CHOICES, default='NORMAL')
    reason = models.TextField(help_text="Reason for needing appointment")
    
    # Contact preferences
    contact_method = models.CharField(max_length=20, choices=[('SMS', 'SMS'), ('EMAIL', 'Email'), ('PHONE', 'Phone')])
    contact_preference = models.CharField(max_length=100, help_text="Preferred contact method details")
    
    # Status
    is_active = models.BooleanField(default=True)
    added_date = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'appointments_waiting_list'
        verbose_name = 'Waiting List Entry'
        verbose_name_plural = 'Waiting List Entries'
        ordering = ['-urgency_level', 'added_date']
        indexes = [
            models.Index(fields=['cabinet', 'is_active', 'urgency_level']),
            models.Index(fields=['cabinet', 'preferred_dentist']),
        ]
    
    def __str__(self):
        return f"{self.patient.full_name} - {self.get_urgency_level_display()}"
