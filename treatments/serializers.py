from rest_framework import serializers
from .models import TreatmentPlan, TreatmentProcedure, TreatmentSession, Prescription, CCAMCode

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
    class Meta:
        model = TreatmentPlan
        fields = '__all__'
