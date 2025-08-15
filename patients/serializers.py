from rest_framework import serializers
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError
from .models import Patient, MedicalHistory, Insurance, PatientConsent
from authentication.serializers import UserSerializer

class PatientSerializer(serializers.ModelSerializer):
    """Serializer for Patient model"""
    user = UserSerializer(read_only=True)
    age = serializers.ReadOnlyField()
    
    class Meta:
        model = Patient
        fields = [
            'id', 'user', 'patient_number', 'first_name', 'last_name', 'date_of_birth',
            'gender', 'phone_number', 'email', 'address', 'city', 'postal_code', 'country',
            'emergency_contact_name', 'emergency_contact_phone', 'emergency_contact_relationship',
            'blood_type', 'allergies', 'medical_conditions', 'current_medications',
            'dental_insurance_provider', 'insurance_policy_number', 'insurance_group_number',
            'insurance_expiry_date', 'preferred_language', 'communication_preferences',
            'is_active', 'is_verified', 'notes', 'age', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'patient_number', 'created_at', 'updated_at']
    
    def validate_phone_number(self, value):
        """Validate phone number format"""
        phone_regex = RegexValidator(
            regex=r'^\+?1?\d{9,15}$',
            message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
        )
        phone_regex(value)
        return value
    
    def validate_emergency_contact_phone(self, value):
        """Validate emergency contact phone format"""
        if value:
            phone_regex = RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
            )
            phone_regex(value)
        return value
    
    def validate_date_of_birth(self, value):
        """Validate date of birth"""
        from datetime import date
        if value and value > date.today():
            raise ValidationError("Date of birth cannot be in the future.")
        return value

class PatientDetailSerializer(PatientSerializer):
    """Detailed serializer for Patient model with related data"""
    medical_history_count = serializers.SerializerMethodField()
    appointments_count = serializers.SerializerMethodField()
    treatment_plans_count = serializers.SerializerMethodField()
    invoices_count = serializers.SerializerMethodField()
    
    class Meta(PatientSerializer.Meta):
        fields = PatientSerializer.Meta.fields + [
            'medical_history_count', 'appointments_count', 'treatment_plans_count', 'invoices_count'
        ]
    
    def get_medical_history_count(self, obj):
        return obj.medical_history.count()
    
    def get_appointments_count(self, obj):
        return obj.appointments.count()
    
    def get_treatment_plans_count(self, obj):
        return obj.treatment_plans.count()
    
    def get_invoices_count(self, obj):
        return obj.invoices.count()

class PatientSearchSerializer(serializers.ModelSerializer):
    """Simplified serializer for patient search results"""
    age = serializers.ReadOnlyField()
    last_appointment = serializers.SerializerMethodField()
    
    class Meta:
        model = Patient
        fields = [
            'id', 'patient_number', 'first_name', 'last_name', 'age', 'gender',
            'phone_number', 'email', 'city', 'is_active', 'last_appointment'
        ]
    
    def get_last_appointment(self, obj):
        """Get the date of the last appointment"""
        last_appt = obj.appointments.filter(status='COMPLETED').order_by('-appointment_date').first()
        return last_appt.appointment_date if last_appt else None

class MedicalHistorySerializer(serializers.ModelSerializer):
    """Serializer for MedicalHistory model"""
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    treating_dentist_name = serializers.CharField(source='treating_dentist.get_full_name', read_only=True)
    
    class Meta:
        model = MedicalHistory
        fields = [
            'id', 'patient', 'patient_name', 'diagnosis', 'symptoms', 'treatment_plan',
            'medications_prescribed', 'tooth_numbers', 'procedure_type', 'ccam_code',
            'treating_dentist', 'treating_dentist_name', 'consultation_date',
            'follow_up_date', 'notes', 'is_resolved', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_consultation_date(self, value):
        """Validate consultation date"""
        from datetime import date
        if value and value > date.today():
            raise ValidationError("Consultation date cannot be in the future.")
        return value
    
    def validate_follow_up_date(self, value):
        """Validate follow-up date"""
        consultation_date = self.initial_data.get('consultation_date')
        if value and consultation_date and value <= consultation_date:
            raise ValidationError("Follow-up date must be after consultation date.")
        return value

class InsuranceSerializer(serializers.ModelSerializer):
    """Serializer for Insurance model"""
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    is_valid = serializers.ReadOnlyField()
    
    class Meta:
        model = Insurance
        fields = [
            'id', 'patient', 'patient_name', 'provider_name', 'policy_number',
            'group_number', 'policy_holder_name', 'relationship_to_patient',
            'coverage_percentage', 'annual_deductible', 'annual_maximum',
            'effective_date', 'expiry_date', 'is_active', 'notes', 'is_valid',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_effective_date(self, value):
        """Validate effective date"""
        from datetime import date
        if value and value < date.today():
            raise ValidationError("Effective date cannot be in the past.")
        return value
    
    def validate_expiry_date(self, value):
        """Validate expiry date"""
        effective_date = self.initial_data.get('effective_date')
        if value and effective_date and value <= effective_date:
            raise ValidationError("Expiry date must be after effective date.")
        return value
    
    def validate_coverage_percentage(self, value):
        """Validate coverage percentage"""
        if value < 0 or value > 100:
            raise ValidationError("Coverage percentage must be between 0 and 100.")
        return value

class PatientConsentSerializer(serializers.ModelSerializer):
    """Serializer for PatientConsent model"""
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    is_valid = serializers.ReadOnlyField()
    
    class Meta:
        model = PatientConsent
        fields = [
            'id', 'patient', 'patient_name', 'consent_type', 'consent_text',
            'consent_date', 'patient_signed', 'signature_date', 'signature_method',
            'witness_name', 'witness_signature', 'expires_on', 'is_active',
            'notes', 'is_valid', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_consent_date(self, value):
        """Validate consent date"""
        from datetime import date
        if value and value > date.today():
            raise ValidationError("Consent date cannot be in the future.")
        return value
    
    def validate_expires_on(self, value):
        """Validate expiry date"""
        consent_date = self.initial_data.get('consent_date')
        if value and consent_date and value <= consent_date:
            raise ValidationError("Expiry date must be after consent date.")
        return value
    
    def validate_signature_date(self, value):
        """Validate signature date"""
        consent_date = self.initial_data.get('consent_date')
        if value and consent_date and value < consent_date:
            raise ValidationError("Signature date cannot be before consent date.")
        return value

class PatientListSerializer(serializers.ModelSerializer):
    """Simplified serializer for patient lists"""
    age = serializers.ReadOnlyField()
    insurance_status = serializers.SerializerMethodField()
    
    class Meta:
        model = Patient
        fields = [
            'id', 'patient_number', 'first_name', 'last_name', 'age', 'gender',
            'phone_number', 'email', 'city', 'is_active', 'insurance_status',
            'created_at'
        ]
    
    def get_insurance_status(self, obj):
        """Get insurance status for the patient"""
        active_insurance = obj.insurance_records.filter(is_active=True).first()
        if active_insurance:
            return {
                'has_insurance': True,
                'provider': active_insurance.provider_name,
                'expires': active_insurance.expiry_date
            }
        return {'has_insurance': False}

class MedicalHistoryListSerializer(serializers.ModelSerializer):
    """Simplified serializer for medical history lists"""
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    treating_dentist_name = serializers.CharField(source='treating_dentist.get_full_name', read_only=True)
    
    class Meta:
        model = MedicalHistory
        fields = [
            'id', 'patient_name', 'diagnosis', 'consultation_date', 'follow_up_date',
            'is_resolved', 'treating_dentist_name', 'created_at'
        ]
