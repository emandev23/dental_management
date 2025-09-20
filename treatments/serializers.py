from rest_framework import serializers
from .models import TreatmentPlan, TreatmentProcedure, TreatmentSession, Prescription, CCAMCode
from patients.models import Patient
from authentication.models import User

class PatientEssentialSerializer(serializers.ModelSerializer):
    """Serializer for essential patient information in treatment plans"""
    full_name = serializers.ReadOnlyField()
    
    class Meta:
        model = Patient
        fields = ['id', 'patient_number', 'first_name', 'last_name', 'full_name', 'phone_number', 'email']

class DentistEssentialSerializer(serializers.ModelSerializer):
    """Serializer for essential dentist information in treatment plans"""
    full_name = serializers.ReadOnlyField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'full_name', 'phone_number', 'email', 'role']

class CCAMCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = CCAMCode
        fields = '__all__'

class TreatmentProcedureSerializer(serializers.ModelSerializer):
    class Meta:
        model = TreatmentProcedure
        fields = '__all__'

class TreatmentSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = TreatmentSession
        fields = '__all__'

class PrescriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prescription
        fields = '__all__'

class TreatmentPlanSerializer(serializers.ModelSerializer):
    """Enhanced treatment plan serializer with patient and dentist details"""
    patient_details = PatientEssentialSerializer(source='patient', read_only=True)
    dentist_details = DentistEssentialSerializer(source='dentist', read_only=True)
    
    class Meta:
        model = TreatmentPlan
        fields = '__all__'
