from rest_framework import serializers
from .models import Invoice, InvoiceItem, Payment, InsuranceClaim, PaymentMethod
from patients.models import Patient

class PatientEssentialSerializer(serializers.ModelSerializer):
    """Serializer for essential patient information in invoices"""
    full_name = serializers.ReadOnlyField()
    
    class Meta:
        model = Patient
        fields = ['id', 'patient_number', 'first_name', 'last_name', 'full_name', 'phone_number', 'email']

class InvoiceItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvoiceItem
        fields = '__all__'

class InvoiceSerializer(serializers.ModelSerializer):
    """Enhanced invoice serializer with patient details and all computed fields"""
    patient_details = PatientEssentialSerializer(source='patient', read_only=True)
    
    class Meta:
        model = Invoice
        fields = [
            'id', 'invoice_number', 'patient', 'treatment_plan', 'issue_date', 
            'due_date', 'payment_terms', 'subtotal', 'tax_rate', 'tax_amount',
            'discount_rate', 'discount_amount', 'total_amount', 'insurance_provider', 
            'insurance_policy_number', 'insurance_coverage', 'insurance_amount',
            'patient_responsibility', 'status', 'sent_date', 'paid_date', 'notes', 
            'internal_notes', 'cabinet', 'patient_details'
        ]
        read_only_fields = [
            'id', 'invoice_number', 'issue_date', 'tax_amount', 'discount_amount',
            'total_amount', 'insurance_amount', 'patient_responsibility', 
            'sent_date', 'paid_date', 'patient_details'
        ]

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            'id', 'invoice', 'patient', 'payment_date', 'amount', 'method', 
            'reference_number', 'status', 'check_number', 'card_last_four', 
            'transaction_id', 'insurance_provider', 'insurance_claim_number',
            'third_party_name', 'third_party_reference', 'notes', 'cabinet'
        ]
        read_only_fields = [
            'id', 'payment_date', 'reference_number', 'processed_date'
        ]

class InsuranceClaimSerializer(serializers.ModelSerializer):
    class Meta:
        model = InsuranceClaim
        fields = '__all__'

class PaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentMethod
        fields = '__all__'
