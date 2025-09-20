from rest_framework import serializers
from .models import Appointment, TimeSlot, AppointmentReminder, WaitingList
from patients.models import Patient
from authentication.models import User

class PatientEssentialSerializer(serializers.ModelSerializer):
    """Serializer for essential patient information in appointments"""
    full_name = serializers.ReadOnlyField()
    
    class Meta:
        model = Patient
        fields = ['id', 'patient_number', 'first_name', 'last_name', 'full_name', 'phone_number', 'email']

class DentistEssentialSerializer(serializers.ModelSerializer):
    """Serializer for essential dentist information in appointments"""
    full_name = serializers.ReadOnlyField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'full_name', 'phone_number', 'email', 'role']

class TimeSlotSerializer(serializers.ModelSerializer):
    class Meta:
        model = TimeSlot
        fields = '__all__'

class AppointmentSerializer(serializers.ModelSerializer):
    """Enhanced appointment serializer with patient and dentist details"""
    patient_details = PatientEssentialSerializer(source='patient', read_only=True)
    dentist_details = DentistEssentialSerializer(source='dentist', read_only=True)
    
    class Meta:
        model = Appointment
        fields = '__all__'

class AppointmentReminderSerializer(serializers.ModelSerializer):
    class Meta:
        model = AppointmentReminder
        fields = '__all__'

class WaitingListSerializer(serializers.ModelSerializer):
    class Meta:
        model = WaitingList
        fields = '__all__'
