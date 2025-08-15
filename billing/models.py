from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from core.models import TenantModel
from authentication.models import User
from patients.models import Patient
from treatments.models import TreatmentProcedure, TreatmentPlan
import uuid

class PaymentMethod(TenantModel):
    """
    Payment method model for storing available payment options
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    name = models.CharField(max_length=100, help_text="Payment method name")
    description = models.TextField(blank=True, help_text="Description of the payment method")
    is_active = models.BooleanField(default=True, help_text="Whether this payment method is available")
    
    # Payment processing details
    requires_processing = models.BooleanField(default=False, help_text="Whether this method requires external processing")
    processing_fee = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Processing fee percentage")
    
    # Display order
    display_order = models.IntegerField(default=0, help_text="Order for display purposes")
    
    class Meta:
        db_table = 'billing_payment_method'
        verbose_name = 'Payment Method'
        verbose_name_plural = 'Payment Methods'
        ordering = ['display_order', 'name']
        indexes = [
            models.Index(fields=['cabinet', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.cabinet.name})"

class Invoice(TenantModel):
    """
    Invoice model for billing patients
    """
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('SENT', 'Sent'),
        ('PAID', 'Paid'),
        ('PARTIALLY_PAID', 'Partially Paid'),
        ('OVERDUE', 'Overdue'),
        ('CANCELLED', 'Cancelled'),
        ('WRITTEN_OFF', 'Written Off'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic information
    invoice_number = models.CharField(max_length=20, unique=True, help_text="Unique invoice number")
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='invoices')
    treatment_plan = models.ForeignKey(TreatmentPlan, on_delete=models.CASCADE, related_name='invoices', null=True, blank=True)
    
    # Billing details
    issue_date = models.DateField(auto_now_add=True)
    due_date = models.DateField(help_text="When payment is due")
    payment_terms = models.CharField(max_length=100, default="Net 30", help_text="Payment terms")
    
    # Financial information
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, help_text="Subtotal before taxes and discounts")
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Tax rate percentage")
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Tax amount")
    discount_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Discount rate percentage")
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Discount amount")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, help_text="Total amount due")
    
    # Insurance information
    insurance_provider = models.CharField(max_length=100, blank=True)
    insurance_policy_number = models.CharField(max_length=50, blank=True)
    insurance_coverage = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Insurance coverage percentage")
    insurance_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Amount covered by insurance")
    patient_responsibility = models.DecimalField(max_digits=10, decimal_places=2, help_text="Amount patient must pay")
    
    # Status and tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    sent_date = models.DateTimeField(null=True, blank=True)
    paid_date = models.DateTimeField(null=True, blank=True)
    
    # Notes
    notes = models.TextField(blank=True, help_text="Additional notes")
    internal_notes = models.TextField(blank=True, help_text="Internal notes not visible to patient")
    
    class Meta:
        db_table = 'billing_invoice'
        verbose_name = 'Invoice'
        verbose_name_plural = 'Invoices'
        ordering = ['-issue_date']
        indexes = [
            models.Index(fields=['cabinet', 'invoice_number']),
            models.Index(fields=['cabinet', 'patient', 'status']),
            models.Index(fields=['cabinet', 'status', 'due_date']),
            models.Index(fields=['cabinet', 'due_date']),
        ]
    
    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.patient.full_name}"
    
    def clean(self):
        if self.due_date < self.issue_date:
            raise ValidationError("Due date cannot be before issue date")
    
    def save(self, *args, **kwargs):
        if not self.invoice_number:
            # Generate invoice number if not provided
            last_invoice = Invoice.objects.filter(cabinet=self.cabinet).order_by('-invoice_number').first()
            if last_invoice:
                try:
                    last_number = int(last_invoice.invoice_number)
                    self.invoice_number = str(last_number + 1).zfill(6)
                except ValueError:
                    self.invoice_number = '000001'
            else:
                self.invoice_number = '000001'
        
        # Calculate amounts
        self.calculate_amounts()
        
        super().save(*args, **kwargs)
    
    def calculate_amounts(self):
        """Calculate all financial amounts"""
        # Calculate tax
        self.tax_amount = self.subtotal * (self.tax_rate / 100)
        
        # Calculate discount
        self.discount_amount = self.subtotal * (self.discount_rate / 100)
        
        # Calculate total
        self.total_amount = self.subtotal + self.tax_amount - self.discount_amount
        
        # Calculate insurance and patient responsibility
        if self.insurance_coverage > 0:
            self.insurance_amount = self.total_amount * (self.insurance_coverage / 100)
            self.patient_responsibility = self.total_amount - self.insurance_amount
        else:
            self.insurance_amount = 0
            self.patient_responsibility = self.total_amount
    
    def mark_sent(self):
        """Mark invoice as sent"""
        self.status = 'SENT'
        self.sent_date = timezone.now()
        self.save()
    
    def mark_paid(self):
        """Mark invoice as paid"""
        self.status = 'PAID'
        self.paid_date = timezone.now()
        self.save()
    
    def is_overdue(self):
        """Check if invoice is overdue"""
        return self.status not in ['PAID', 'CANCELLED', 'WRITTEN_OFF'] and timezone.now().date() > self.due_date
    
    def get_balance_due(self):
        """Get remaining balance due"""
        if self.status == 'PAID':
            return 0
        
        total_paid = sum(payment.amount for payment in self.payments.filter(status='COMPLETED'))
        return max(0, self.patient_responsibility - total_paid)

class InvoiceItem(TenantModel):
    """
    Individual items on an invoice
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic information
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='items')
    treatment_procedure = models.ForeignKey(TreatmentProcedure, on_delete=models.CASCADE, related_name='invoice_items', null=True, blank=True)
    
    # Item details
    description = models.CharField(max_length=200, help_text="Description of the item")
    quantity = models.IntegerField(default=1, help_text="Quantity of the item")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Unit price")
    total_price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Total price for this item")
    
    # CCAM code reference
    ccam_code = models.CharField(max_length=20, blank=True, help_text="CCAM procedure code if applicable")
    
    # Notes
    notes = models.TextField(blank=True, help_text="Additional notes about this item")
    
    class Meta:
        db_table = 'billing_invoice_item'
        verbose_name = 'Invoice Item'
        verbose_name_plural = 'Invoice Items'
        indexes = [
            models.Index(fields=['cabinet', 'invoice']),
            models.Index(fields=['cabinet', 'treatment_procedure']),
        ]
    
    def __str__(self):
        return f"{self.description} - {self.invoice.invoice_number}"
    
    def save(self, *args, **kwargs):
        # Calculate total price
        self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)
        
        # Update invoice subtotal
        self.invoice.subtotal = sum(item.total_price for item in self.invoice.items.all())
        self.invoice.save()

class Payment(TenantModel):
    """
    Payment records for invoices
    """
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('PROCESSING', 'Processing'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('CANCELLED', 'Cancelled'),
        ('REFUNDED', 'Refunded'),
    ]
    
    METHOD_CHOICES = [
        ('CASH', 'Cash'),
        ('CHECK', 'Check'),
        ('CREDIT_CARD', 'Credit Card'),
        ('DEBIT_CARD', 'Debit Card'),
        ('BANK_TRANSFER', 'Bank Transfer'),
        ('INSURANCE', 'Insurance'),
        ('THIRD_PARTY', 'Third Party'),
        ('ONLINE', 'Online Payment'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic information
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='payments')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='payments')
    
    # Payment details
    payment_date = models.DateField(auto_now_add=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, help_text="Payment amount")
    method = models.CharField(max_length=20, choices=METHOD_CHOICES)
    reference_number = models.CharField(max_length=100, blank=True, help_text="Payment reference number")
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    processed_date = models.DateTimeField(null=True, blank=True)
    
    # Method-specific details
    check_number = models.CharField(max_length=50, blank=True, help_text="Check number if paying by check")
    card_last_four = models.CharField(max_length=4, blank=True, help_text="Last 4 digits of card")
    transaction_id = models.CharField(max_length=100, blank=True, help_text="Transaction ID from payment processor")
    
    # Insurance/Third party details
    insurance_provider = models.CharField(max_length=100, blank=True)
    insurance_claim_number = models.CharField(max_length=50, blank=True)
    third_party_name = models.CharField(max_length=100, blank=True)
    third_party_reference = models.CharField(max_length=100, blank=True)
    
    # Notes
    notes = models.TextField(blank=True, help_text="Additional notes about the payment")
    
    class Meta:
        db_table = 'billing_payment'
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'
        ordering = ['-payment_date']
        indexes = [
            models.Index(fields=['cabinet', 'invoice', 'payment_date']),
            models.Index(fields=['cabinet', 'patient', 'payment_date']),
            models.Index(fields=['cabinet', 'status', 'payment_date']),
            models.Index(fields=['cabinet', 'method']),
        ]
    
    def __str__(self):
        return f"Payment {self.reference_number} - {self.amount} ({self.get_method_display()})"
    
    def clean(self):
        if self.amount <= 0:
            raise ValidationError("Payment amount must be positive")
    
    def save(self, *args, **kwargs):
        if not self.reference_number:
            # Generate reference number if not provided
            last_payment = Payment.objects.filter(cabinet=self.cabinet).order_by('-reference_number').first()
            if last_payment:
                try:
                    last_number = int(last_payment.reference_number)
                    self.reference_number = str(last_number + 1).zfill(6)
                except ValueError:
                    self.reference_number = '000001'
            else:
                self.reference_number = '000001'
        
        super().save(*args, **kwargs)
        
        # Update invoice status if payment is completed
        if self.status == 'COMPLETED':
            self.processed_date = timezone.now()
            self.save()
            
            # Check if invoice is fully paid
            if self.invoice.get_balance_due() <= 0:
                self.invoice.mark_paid()

class InsuranceClaim(TenantModel):
    """
    Insurance claims for treatments
    """
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('SUBMITTED', 'Submitted'),
        ('PROCESSING', 'Processing'),
        ('APPROVED', 'Approved'),
        ('PARTIALLY_APPROVED', 'Partially Approved'),
        ('DENIED', 'Denied'),
        ('PAID', 'Paid'),
        ('CLOSED', 'Closed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic information
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='insurance_claims')
    treatment_plan = models.ForeignKey(TreatmentPlan, on_delete=models.CASCADE, related_name='insurance_claims')
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='insurance_claims')
    
    # Insurance details
    insurance_provider = models.CharField(max_length=100)
    policy_number = models.CharField(max_length=50)
    group_number = models.CharField(max_length=50, blank=True)
    
    # Claim details
    claim_number = models.CharField(max_length=50, blank=True, help_text="Insurance claim number")
    claim_date = models.DateField(auto_now_add=True)
    service_date = models.DateField(help_text="Date of service")
    
    # Financial information
    total_claimed = models.DecimalField(max_digits=10, decimal_places=2, help_text="Total amount claimed")
    approved_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    denied_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    patient_responsibility = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Status and tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    submitted_date = models.DateTimeField(null=True, blank=True)
    response_date = models.DateTimeField(null=True, blank=True)
    
    # Response details
    response_notes = models.TextField(blank=True, help_text="Notes from insurance response")
    denial_reason = models.TextField(blank=True, help_text="Reason for denial if applicable")
    
    # Notes
    notes = models.TextField(blank=True, help_text="Additional notes")
    
    class Meta:
        db_table = 'billing_insurance_claim'
        verbose_name = 'Insurance Claim'
        verbose_name_plural = 'Insurance Claims'
        ordering = ['-claim_date']
        indexes = [
            models.Index(fields=['cabinet', 'patient', 'status']),
            models.Index(fields=['cabinet', 'insurance_provider', 'status']),
            models.Index(fields=['cabinet', 'claim_date']),
        ]
    
    def __str__(self):
        return f"Claim {self.claim_number} - {self.patient.full_name}"
    
    def submit(self):
        """Submit the insurance claim"""
        self.status = 'SUBMITTED'
        self.submitted_date = timezone.now()
        self.save()
    
    def process_response(self, approved_amount, denied_amount, response_notes, denial_reason=""):
        """Process insurance response"""
        self.approved_amount = approved_amount
        self.denied_amount = denied_amount
        self.response_notes = response_notes
        self.denial_reason = denial_reason
        self.response_date = timezone.now()
        
        # Calculate patient responsibility
        if approved_amount and denied_amount:
            self.patient_responsibility = self.total_claimed - approved_amount
        
        # Update status
        if denied_amount == 0:
            self.status = 'APPROVED'
        elif approved_amount == 0:
            self.status = 'DENIED'
        else:
            self.status = 'PARTIALLY_APPROVED'
        
        self.save()
