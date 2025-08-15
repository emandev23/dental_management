from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.db.models import Count, Q
from .models import Patient, MedicalHistory, Insurance, PatientConsent

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = [
        'patient_number', 'full_name', 'age', 'gender', 'phone_number', 
        'city', 'is_active', 'is_verified', 'cabinet', 'created_at'
    ]
    list_filter = [
        'is_active', 'is_verified', 'gender', 'city', 'country', 
        'blood_type', 'cabinet', 'created_at'
    ]
    search_fields = [
        'first_name', 'last_name', 'patient_number', 'phone_number', 
        'email', 'address'
    ]
    readonly_fields = ['id', 'patient_number', 'created_at', 'updated_at']
    list_per_page = 25
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('patient_number', 'user', 'first_name', 'last_name', 'date_of_birth', 'gender')
        }),
        ('Contact Information', {
            'fields': ('phone_number', 'email', 'address', 'city', 'postal_code', 'country')
        }),
        ('Emergency Contact', {
            'fields': ('emergency_contact_name', 'emergency_contact_phone', 'emergency_contact_relationship')
        }),
        ('Medical Information', {
            'fields': ('blood_type', 'allergies', 'medical_conditions', 'current_medications'),
            'classes': ('collapse',)
        }),
        ('Insurance Information', {
            'fields': ('dental_insurance_provider', 'insurance_policy_number', 'insurance_group_number', 'insurance_expiry_date'),
            'classes': ('collapse',)
        }),
        ('Preferences & Status', {
            'fields': ('preferred_language', 'communication_preferences', 'is_active', 'is_verified', 'notes')
        }),
        ('System Information', {
            'fields': ('id', 'cabinet', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"
    full_name.short_description = 'Full Name'
    
    def age(self, obj):
        return obj.age
    age.short_description = 'Age'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('cabinet', 'user')
    
    def get_list_display(self, request):
        if request.user.is_superuser:
            return self.list_display
        # Non-superusers see limited fields
        return ['patient_number', 'full_name', 'age', 'gender', 'phone_number', 'city', 'is_active']

@admin.register(MedicalHistory)
class MedicalHistoryAdmin(admin.ModelAdmin):
    list_display = [
        'patient_name', 'diagnosis', 'consultation_date', 'treating_dentist_name',
        'is_resolved', 'cabinet', 'created_at'
    ]
    list_filter = [
        'is_resolved', 'consultation_date', 'cabinet', 'created_at'
    ]
    search_fields = [
        'patient__first_name', 'patient__last_name', 'diagnosis', 'notes'
    ]
    readonly_fields = ['id', 'created_at', 'updated_at']
    list_per_page = 25
    
    fieldsets = (
        ('Patient Information', {
            'fields': ('patient', 'cabinet')
        }),
        ('Medical Details', {
            'fields': ('diagnosis', 'symptoms', 'treatment_plan', 'medications_prescribed')
        }),
        ('Dental Information', {
            'fields': ('tooth_numbers', 'procedure_type', 'ccam_code')
        }),
        ('Treatment Information', {
            'fields': ('treating_dentist', 'consultation_date', 'follow_up_date')
        }),
        ('Status & Notes', {
            'fields': ('is_resolved', 'notes')
        }),
        ('System Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def patient_name(self, obj):
        return obj.patient.full_name
    patient_name.short_description = 'Patient Name'
    
    def treating_dentist_name(self, obj):
        return obj.treating_dentist.get_full_name() if obj.treating_dentist else 'N/A'
    treating_dentist_name.short_description = 'Treating Dentist'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('patient', 'treating_dentist', 'cabinet')

@admin.register(Insurance)
class InsuranceAdmin(admin.ModelAdmin):
    list_display = [
        'provider_name', 'patient_name', 'policy_number', 'coverage_percentage',
        'effective_date', 'expiry_date', 'is_active', 'cabinet'
    ]
    list_filter = [
        'is_active', 'provider_name', 'effective_date', 'expiry_date', 'cabinet'
    ]
    search_fields = [
        'provider_name', 'policy_number', 'patient__first_name', 'patient__last_name'
    ]
    readonly_fields = ['id', 'created_at', 'updated_at']
    list_per_page = 25
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('patient', 'cabinet', 'provider_name', 'policy_number', 'group_number')
        }),
        ('Policy Details', {
            'fields': ('policy_holder_name', 'relationship_to_patient')
        }),
        ('Coverage Information', {
            'fields': ('coverage_percentage', 'annual_deductible', 'annual_maximum')
        }),
        ('Dates', {
            'fields': ('effective_date', 'expiry_date')
        }),
        ('Status & Notes', {
            'fields': ('is_active', 'notes')
        }),
        ('System Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def patient_name(self, obj):
        return obj.patient.full_name
    patient_name.short_description = 'Patient Name'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('patient', 'cabinet')

@admin.register(PatientConsent)
class PatientConsentAdmin(admin.ModelAdmin):
    list_display = [
        'consent_type', 'patient_name', 'consent_date', 'patient_signed',
        'expires_on', 'is_active', 'cabinet'
    ]
    list_filter = [
        'consent_type', 'patient_signed', 'consent_date', 'expires_on', 'is_active', 'cabinet'
    ]
    search_fields = [
        'consent_type', 'patient__first_name', 'patient__last_name', 'consent_text'
    ]
    readonly_fields = ['id', 'created_at', 'updated_at']
    list_per_page = 25
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('patient', 'cabinet', 'consent_type', 'consent_text')
        }),
        ('Consent Details', {
            'fields': ('consent_date', 'expires_on')
        }),
        ('Patient Acknowledgment', {
            'fields': ('patient_signed', 'signature_date', 'signature_method')
        }),
        ('Witness Information', {
            'fields': ('witness_name', 'witness_signature')
        }),
        ('Status & Notes', {
            'fields': ('is_active', 'notes')
        }),
        ('System Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def patient_name(self, obj):
        return obj.patient.full_name
    patient_name.short_description = 'Patient Name'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('patient', 'cabinet')
