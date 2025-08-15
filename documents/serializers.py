from rest_framework import serializers
from .models import PatientDocument, TreatmentDocument, DocumentType, DocumentConsent, DocumentAuditLog

class DocumentTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentType
        fields = '__all__'

class PatientDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PatientDocument
        fields = '__all__'

class TreatmentDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = TreatmentDocument
        fields = '__all__'

class DocumentConsentSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentConsent
        fields = '__all__'

class DocumentAuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentAuditLog
        fields = '__all__'
