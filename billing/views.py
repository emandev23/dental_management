from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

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
