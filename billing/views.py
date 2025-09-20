from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
import csv
import json
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

from .models import Invoice, InvoiceItem, Payment, InsuranceClaim, PaymentMethod
from .serializers import (
    InvoiceSerializer, InvoiceItemSerializer, 
    PaymentSerializer, InsuranceClaimSerializer, PaymentMethodSerializer
)
from core.middleware import get_current_tenant

class InvoiceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing invoices
    """
    serializer_class = InvoiceSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        try:
            print(f"🔍 DEBUG BILLING: Starting get_queryset for Invoice")
            print(f"🔍 DEBUG BILLING: Current user: {self.request.user}")
            print(f"🔍 DEBUG BILLING: User authenticated: {self.request.user.is_authenticated}")
            
            if self.request.user.is_authenticated:
                print(f"🔍 DEBUG BILLING: User ID: {self.request.user.id}")
                print(f"🔍 DEBUG BILLING: User email: {self.request.user.email}")
                print(f"🔍 DEBUG BILLING: User role: {getattr(self.request.user, 'role', 'No role')}")
                print(f"🔍 DEBUG BILLING: User cabinet: {getattr(self.request.user, 'cabinet', 'No cabinet')}")
                if hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
                    print(f"🔍 DEBUG BILLING: Cabinet ID: {self.request.user.cabinet.id}")
                    print(f"🔍 DEBUG BILLING: Cabinet name: {self.request.user.cabinet.name}")
            
            tenant = get_current_tenant()
            print(f"🔍 DEBUG BILLING: Middleware tenant: {tenant}")
            
            # If tenant is identified by middleware, use it
            if tenant:
                print(f"🔍 DEBUG BILLING: Using middleware tenant: {tenant.id} - {tenant.name}")
                queryset = Invoice.objects.filter(cabinet=tenant)
                print(f"🔍 DEBUG BILLING: Found {queryset.count()} invoices with middleware tenant")
                return queryset
            
            # Fallback: try to get tenant from authenticated user
            if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
                print(f"🔍 DEBUG BILLING: Using user cabinet: {self.request.user.cabinet.id} - {self.request.user.cabinet.name}")
                queryset = Invoice.objects.filter(cabinet=self.request.user.cabinet)
                print(f"🔍 DEBUG BILLING: Found {queryset.count()} invoices with user cabinet")
                return queryset
            
            # If still no tenant found, check what's in the database
            print("🔍 DEBUG BILLING: No tenant found, checking database...")
            all_invoices = Invoice.objects.all()
            print(f"🔍 DEBUG BILLING: Total invoices in database: {all_invoices.count()}")
            
            if all_invoices.exists():
                for invoice in all_invoices[:5]:  # Show first 5 invoices
                    print(f"🔍 DEBUG BILLING: Invoice {invoice.id}: cabinet={invoice.cabinet}")
            
            print("🔍 DEBUG BILLING: Returning empty queryset")
            return Invoice.objects.none()
            
        except Exception as e:
            print(f"❌ ERROR BILLING: Exception in get_queryset: {str(e)}")
            print(f"❌ ERROR BILLING: Exception type: {type(e).__name__}")
            import traceback
            print(f"❌ ERROR BILLING: Traceback: {traceback.format_exc()}")
            return Invoice.objects.none()
    
    @action(detail=False, methods=['get'], url_path='export/csv')
    def export_csv(self, request):
        """
        Export invoices to Excel format (.xlsx) with comprehensive data
        """
        try:
            # Get filtered queryset
            queryset = self.get_queryset()
            
            # Apply filters from query parameters
            patient_id = request.query_params.get('patient')
            status = request.query_params.get('status')
            start_date = request.query_params.get('start_date')
            end_date = request.query_params.get('end_date')
            treatment_plan = request.query_params.get('treatment_plan')
            
            if patient_id:
                queryset = queryset.filter(patient_id=patient_id)
            if status:
                queryset = queryset.filter(status=status)
            if start_date:
                queryset = queryset.filter(issue_date__gte=start_date)
            if end_date:
                queryset = queryset.filter(issue_date__lte=end_date)
            if treatment_plan:
                queryset = queryset.filter(treatment_plan_id=treatment_plan)
            
            # Prefetch related data for better performance
            queryset = queryset.select_related(
                'patient', 'treatment_plan', 'treatment_plan__dentist'
            ).prefetch_related('items', 'payments')
            
            # Create Excel workbook
            wb = Workbook()
            ws = wb.active
            ws.title = "Invoices Export"
            
            # Define headers
            headers = [
                'Invoice ID',
                'Invoice Number',
                'Issue Date',
                'Due Date',
                'Payment Terms',
                'Status',
                'Patient ID',
                'Patient Name',
                'Patient Number',
                'Patient Phone',
                'Patient Email',
                'Treatment Plan ID',
                'Treatment Plan Title',
                'Treatment Plan Status',
                'Dentist ID',
                'Dentist Name',
                'Dentist Email',
                'Subtotal',
                'Tax Rate (%)',
                'Tax Amount',
                'Discount Rate (%)',
                'Discount Amount',
                'Total Amount',
                'Insurance Provider',
                'Insurance Policy Number',
                'Insurance Coverage (%)',
                'Insurance Amount',
                'Patient Responsibility',
                'Total Paid',
                'Balance Due',
                'Sent Date',
                'Paid Date',
                'Notes',
                'Internal Notes',
                'Invoice Items Count',
                'Payments Count'
            ]
            
            # Style headers
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            header_alignment = Alignment(horizontal="center", vertical="center")
            
            # Write headers
            for col_num, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col_num, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
            
            # Write invoice data
            row_num = 2
            for invoice in queryset:
                # Get treatment plan info
                treatment_plan_title = ""
                treatment_plan_status = ""
                dentist_name = ""
                dentist_email = ""
                
                if invoice.treatment_plan:
                    treatment_plan_title = invoice.treatment_plan.title or ""
                    treatment_plan_status = invoice.treatment_plan.status or ""
                    if invoice.treatment_plan.dentist:
                        dentist_name = invoice.treatment_plan.dentist.get_full_name() or ""
                        dentist_email = invoice.treatment_plan.dentist.email or ""
                
                # Calculate total paid and balance
                total_paid = sum(payment.amount for payment in invoice.payments.filter(status='COMPLETED'))
                balance_due = max(0, invoice.patient_responsibility - total_paid)
                
                # Format dates
                issue_date = invoice.issue_date.strftime('%Y-%m-%d') if invoice.issue_date else ""
                due_date = invoice.due_date.strftime('%Y-%m-%d') if invoice.due_date else ""
                sent_date = invoice.sent_date.strftime('%Y-%m-%d %H:%M:%S') if invoice.sent_date else ""
                paid_date = invoice.paid_date.strftime('%Y-%m-%d %H:%M:%S') if invoice.paid_date else ""
                
                row_data = [
                    str(invoice.id),
                    invoice.invoice_number or "",
                    issue_date,
                    due_date,
                    invoice.payment_terms or "",
                    invoice.status or "",
                    str(invoice.patient.id),
                    invoice.patient.full_name or "",
                    invoice.patient.patient_number or "",
                    invoice.patient.phone_number or "",
                    invoice.patient.email or "",
                    str(invoice.treatment_plan.id) if invoice.treatment_plan else "",
                    treatment_plan_title,
                    treatment_plan_status,
                    str(invoice.treatment_plan.dentist.id) if invoice.treatment_plan and invoice.treatment_plan.dentist else "",
                    dentist_name,
                    dentist_email,
                    float(invoice.subtotal) if invoice.subtotal else 0.00,
                    float(invoice.tax_rate) if invoice.tax_rate else 0.00,
                    float(invoice.tax_amount) if invoice.tax_amount else 0.00,
                    float(invoice.discount_rate) if invoice.discount_rate else 0.00,
                    float(invoice.discount_amount) if invoice.discount_amount else 0.00,
                    float(invoice.total_amount) if invoice.total_amount else 0.00,
                    invoice.insurance_provider or "",
                    invoice.insurance_policy_number or "",
                    float(invoice.insurance_coverage) if invoice.insurance_coverage else 0.00,
                    float(invoice.insurance_amount) if invoice.insurance_amount else 0.00,
                    float(invoice.patient_responsibility) if invoice.patient_responsibility else 0.00,
                    float(total_paid),
                    float(balance_due),
                    sent_date,
                    paid_date,
                    invoice.notes or "",
                    invoice.internal_notes or "",
                    invoice.items.count(),
                    invoice.payments.count()
                ]
                
                # Write row data
                for col_num, value in enumerate(row_data, 1):
                    ws.cell(row=row_num, column=col_num, value=value)
                
                row_num += 1
            
            # Auto-adjust column widths
            for col_num in range(1, len(headers) + 1):
                column_letter = get_column_letter(col_num)
                max_length = 0
                for row in ws[column_letter]:
                    try:
                        if len(str(row.value)) > max_length:
                            max_length = len(str(row.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)  # Cap at 50 characters
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Create HTTP response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="invoices_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx"'
            
            # Save workbook to response
            wb.save(response)
            
            return response
            
        except Exception as e:
            return Response(
                {'error': f'Export failed: {str(e)}'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['get'], url_path='export/csv')
    def export_single_csv(self, request, pk=None):
        """
        Export a single invoice to Excel format (.xlsx) by ID
        """
        try:
            # Get the specific invoice
            invoice = self.get_object()
            
            # Prefetch related data for better performance
            invoice = Invoice.objects.select_related(
                'patient', 'treatment_plan', 'treatment_plan__dentist'
            ).prefetch_related('items', 'payments').get(id=pk)
            
            # Create Excel workbook
            wb = Workbook()
            ws = wb.active
            ws.title = f"Invoice {invoice.invoice_number or invoice.id}"
            
            # Define headers
            headers = [
                'Invoice ID',
                'Invoice Number',
                'Issue Date',
                'Due Date',
                'Payment Terms',
                'Status',
                'Patient ID',
                'Patient Name',
                'Patient Number',
                'Patient Phone',
                'Patient Email',
                'Treatment Plan ID',
                'Treatment Plan Title',
                'Treatment Plan Status',
                'Dentist ID',
                'Dentist Name',
                'Dentist Email',
                'Subtotal',
                'Tax Rate (%)',
                'Tax Amount',
                'Discount Rate (%)',
                'Discount Amount',
                'Total Amount',
                'Insurance Provider',
                'Insurance Policy Number',
                'Insurance Coverage (%)',
                'Insurance Amount',
                'Patient Responsibility',
                'Total Paid',
                'Balance Due',
                'Sent Date',
                'Paid Date',
                'Notes',
                'Internal Notes',
                'Invoice Items Count',
                'Payments Count'
            ]
            
            # Style headers
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            header_alignment = Alignment(horizontal="center", vertical="center")
            
            # Write headers
            for col_num, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col_num, value=header)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
            
            # Get treatment plan info
            treatment_plan_title = ""
            treatment_plan_status = ""
            dentist_name = ""
            dentist_email = ""
            
            if invoice.treatment_plan:
                treatment_plan_title = invoice.treatment_plan.title or ""
                treatment_plan_status = invoice.treatment_plan.status or ""
                if invoice.treatment_plan.dentist:
                    dentist_name = invoice.treatment_plan.dentist.get_full_name() or ""
                    dentist_email = invoice.treatment_plan.dentist.email or ""
            
            # Calculate total paid and balance
            total_paid = sum(payment.amount for payment in invoice.payments.filter(status='COMPLETED'))
            balance_due = max(0, invoice.patient_responsibility - total_paid)
            
            # Format dates
            issue_date = invoice.issue_date.strftime('%Y-%m-%d') if invoice.issue_date else ""
            due_date = invoice.due_date.strftime('%Y-%m-%d') if invoice.due_date else ""
            sent_date = invoice.sent_date.strftime('%Y-%m-%d %H:%M:%S') if invoice.sent_date else ""
            paid_date = invoice.paid_date.strftime('%Y-%m-%d %H:%M:%S') if invoice.paid_date else ""
            
            # Prepare row data
            row_data = [
                str(invoice.id),
                invoice.invoice_number or "",
                issue_date,
                due_date,
                invoice.payment_terms or "",
                invoice.status or "",
                str(invoice.patient.id),
                invoice.patient.full_name or "",
                invoice.patient.patient_number or "",
                invoice.patient.phone_number or "",
                invoice.patient.email or "",
                str(invoice.treatment_plan.id) if invoice.treatment_plan else "",
                treatment_plan_title,
                treatment_plan_status,
                str(invoice.treatment_plan.dentist.id) if invoice.treatment_plan and invoice.treatment_plan.dentist else "",
                dentist_name,
                dentist_email,
                float(invoice.subtotal) if invoice.subtotal else 0.00,
                float(invoice.tax_rate) if invoice.tax_rate else 0.00,
                float(invoice.tax_amount) if invoice.tax_amount else 0.00,
                float(invoice.discount_rate) if invoice.discount_rate else 0.00,
                float(invoice.discount_amount) if invoice.discount_amount else 0.00,
                float(invoice.total_amount) if invoice.total_amount else 0.00,
                invoice.insurance_provider or "",
                invoice.insurance_policy_number or "",
                float(invoice.insurance_coverage) if invoice.insurance_coverage else 0.00,
                float(invoice.insurance_amount) if invoice.insurance_amount else 0.00,
                float(invoice.patient_responsibility) if invoice.patient_responsibility else 0.00,
                float(total_paid),
                float(balance_due),
                sent_date,
                paid_date,
                invoice.notes or "",
                invoice.internal_notes or "",
                invoice.items.count(),
                invoice.payments.count()
            ]
            
            # Write row data
            for col_num, value in enumerate(row_data, 1):
                ws.cell(row=2, column=col_num, value=value)
            
            # Auto-adjust column widths
            for col_num in range(1, len(headers) + 1):
                column_letter = get_column_letter(col_num)
                max_length = 0
                for row in ws[column_letter]:
                    try:
                        if len(str(row.value)) > max_length:
                            max_length = len(str(row.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)  # Cap at 50 characters
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Create HTTP response
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="invoice_{invoice.invoice_number or invoice.id}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx"'
            
            # Save workbook to response
            wb.save(response)
            
            return response
            
        except Invoice.DoesNotExist:
            return Response(
                {'error': 'Invoice not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': f'Export failed: {str(e)}'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class InvoiceItemViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing invoice items
    """
    serializer_class = InvoiceItemSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        tenant = get_current_tenant()
        
        # If tenant is identified by middleware, use it
        if tenant:
            return InvoiceItem.objects.filter(cabinet=tenant)
        
        # Fallback: try to get tenant from authenticated user
        if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
            return InvoiceItem.objects.filter(cabinet=self.request.user.cabinet)
        
        # If still no tenant found, return empty queryset
        return InvoiceItem.objects.none()

class PaymentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing payments
    """
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        tenant = get_current_tenant()
        
        # If tenant is identified by middleware, use it
        if tenant:
            return Payment.objects.filter(cabinet=tenant)
        
        # Fallback: try to get tenant from authenticated user
        if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
            return Payment.objects.filter(cabinet=self.request.user.cabinet)
        
        # If still no tenant found, return empty queryset
        return Payment.objects.none()

class InsuranceClaimViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing insurance claims
    """
    serializer_class = InsuranceClaimSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        tenant = get_current_tenant()
        
        # If tenant is identified by middleware, use it
        if tenant:
            return InsuranceClaim.objects.filter(cabinet=tenant)
        
        # Fallback: try to get tenant from authenticated user
        if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
            return InsuranceClaim.objects.filter(cabinet=self.request.user.cabinet)
        
        # If still no tenant found, return empty queryset
        return InsuranceClaim.objects.none()

class PaymentMethodViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing payment methods
    """
    serializer_class = PaymentMethodSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        tenant = get_current_tenant()
        
        # If tenant is identified by middleware, use it
        if tenant:
            return PaymentMethod.objects.filter(cabinet=tenant)
        
        # Fallback: try to get tenant from authenticated user
        if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
            return PaymentMethod.objects.filter(cabinet=self.request.user.cabinet)
        
        # If still no tenant found, return empty queryset
        return PaymentMethod.objects.none()
