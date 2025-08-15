from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import PatientDocument, TreatmentDocument, DocumentType, DocumentConsent, DocumentAuditLog
from .serializers import (
    PatientDocumentSerializer, TreatmentDocumentSerializer, 
    DocumentTypeSerializer, DocumentConsentSerializer, DocumentAuditLogSerializer
)
from core.middleware import get_current_tenant

class PatientDocumentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing patient documents
    """
    serializer_class = PatientDocumentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        try:
            print(f"🔍 DEBUG DOCUMENTS: Starting get_queryset for PatientDocument")
            print(f"🔍 DEBUG DOCUMENTS: Current user: {self.request.user}")
            print(f"🔍 DEBUG DOCUMENTS: User authenticated: {self.request.user.is_authenticated}")
            
            if self.request.user.is_authenticated:
                print(f"🔍 DEBUG DOCUMENTS: User ID: {self.request.user.id}")
                print(f"🔍 DEBUG DOCUMENTS: User email: {self.request.user.email}")
                print(f"🔍 DEBUG DOCUMENTS: User role: {getattr(self.request.user, 'role', 'No role')}")
                print(f"🔍 DEBUG DOCUMENTS: User cabinet: {getattr(self.request.user, 'cabinet', 'No cabinet')}")
                if hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
                    print(f"🔍 DEBUG DOCUMENTS: Cabinet ID: {self.request.user.cabinet.id}")
                    print(f"🔍 DEBUG DOCUMENTS: Cabinet name: {self.request.user.cabinet.name}")
            
            tenant = get_current_tenant()
            print(f"🔍 DEBUG DOCUMENTS: Middleware tenant: {tenant}")
            
            # If tenant is identified by middleware, use it
            if tenant:
                print(f"🔍 DEBUG DOCUMENTS: Using middleware tenant: {tenant.id} - {tenant.name}")
                queryset = PatientDocument.objects.filter(cabinet=tenant)
                print(f"🔍 DEBUG DOCUMENTS: Found {queryset.count()} documents with middleware tenant")
                return queryset
            
            # Fallback: try to get tenant from authenticated user
            if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
                print(f"🔍 DEBUG DOCUMENTS: Using user cabinet: {self.request.user.cabinet.id} - {self.request.user.cabinet.name}")
                queryset = PatientDocument.objects.filter(cabinet=self.request.user.cabinet)
                print(f"🔍 DEBUG DOCUMENTS: Found {queryset.count()} documents with user cabinet")
                return queryset
            
            # If still no tenant found, check what's in the database
            print("🔍 DEBUG DOCUMENTS: No tenant found, checking database...")
            all_documents = PatientDocument.objects.all()
            print(f"🔍 DEBUG DOCUMENTS: Total documents in database: {all_documents.count()}")
            
            if all_documents.exists():
                for doc in all_documents[:5]:  # Show first 5 documents
                    print(f"🔍 DEBUG DOCUMENTS: Document {doc.id}: cabinet={doc.cabinet}")
            
            print("🔍 DEBUG DOCUMENTS: Returning empty queryset")
            return PatientDocument.objects.none()
            
        except Exception as e:
            print(f"❌ ERROR DOCUMENTS: Exception in get_queryset: {str(e)}")
            print(f"❌ ERROR DOCUMENTS: Exception type: {type(e).__name__}")
            import traceback
            print(f"❌ ERROR DOCUMENTS: Traceback: {traceback.format_exc()}")
            return PatientDocument.objects.none()

class TreatmentDocumentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing treatment documents
    """
    serializer_class = TreatmentDocumentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        tenant = get_current_tenant()
        
        # If tenant is identified by middleware, use it
        if tenant:
            return TreatmentDocument.objects.filter(cabinet=tenant)
        
        # Fallback: try to get tenant from authenticated user
        if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
            return TreatmentDocument.objects.filter(cabinet=self.request.user.cabinet)
        
        # If still no tenant found, return empty queryset
        return TreatmentDocument.objects.none()

class DocumentTypeViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing document types (read-only)
    """
    serializer_class = DocumentTypeSerializer
    permission_classes = [IsAuthenticated]
    queryset = DocumentType.objects.filter(is_active=True)

class DocumentConsentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing document consents
    """
    serializer_class = DocumentConsentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        tenant = get_current_tenant()
        
        # If tenant is identified by middleware, use it
        if tenant:
            return DocumentConsent.objects.filter(cabinet=tenant)
        
        # Fallback: try to get tenant from authenticated user
        if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
            return DocumentConsent.objects.filter(cabinet=self.request.user.cabinet)
        
        # If still no tenant found, return empty queryset
        return DocumentConsent.objects.none()

class DocumentAuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing document audit logs (read-only)
    """
    serializer_class = DocumentAuditLogSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        tenant = get_current_tenant()
        
        # If tenant is identified by middleware, use it
        if tenant:
            return DocumentAuditLog.objects.filter(cabinet=tenant)
        
        # Fallback: try to get tenant from authenticated user
        if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
            return DocumentAuditLog.objects.filter(cabinet=self.request.user.cabinet)
        
        # If still no tenant found, return empty queryset
        return DocumentAuditLog.objects.none()
