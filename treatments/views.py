from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import TreatmentPlan, TreatmentProcedure, TreatmentSession, Prescription, CCAMCode
from .serializers import (
    TreatmentPlanSerializer, TreatmentProcedureSerializer, 
    TreatmentSessionSerializer, PrescriptionSerializer, CCAMCodeSerializer
)
from core.middleware import get_current_tenant

class TreatmentPlanViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing treatment plans
    """
    serializer_class = TreatmentPlanSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        try:
            print(f"🔍 DEBUG TREATMENTS: Starting get_queryset for TreatmentPlan")
            print(f"🔍 DEBUG TREATMENTS: Current user: {self.request.user}")
            print(f"🔍 DEBUG TREATMENTS: User authenticated: {self.request.user.is_authenticated}")
            
            if self.request.user.is_authenticated:
                print(f"🔍 DEBUG TREATMENTS: User ID: {self.request.user.id}")
                print(f"🔍 DEBUG TREATMENTS: User email: {self.request.user.email}")
                print(f"🔍 DEBUG TREATMENTS: User role: {getattr(self.request.user, 'role', 'No role')}")
                print(f"🔍 DEBUG TREATMENTS: User cabinet: {getattr(self.request.user, 'cabinet', 'No cabinet')}")
                if hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
                    print(f"🔍 DEBUG TREATMENTS: Cabinet ID: {self.request.user.cabinet.id}")
                    print(f"🔍 DEBUG TREATMENTS: Cabinet name: {self.request.user.cabinet.name}")
            
            tenant = get_current_tenant()
            print(f"🔍 DEBUG TREATMENTS: Middleware tenant: {tenant}")
            
            # If tenant is identified by middleware, use it
            if tenant:
                print(f"🔍 DEBUG TREATMENTS: Using middleware tenant: {tenant.id} - {tenant.name}")
                queryset = TreatmentPlan.objects.filter(cabinet=tenant)
                print(f"🔍 DEBUG TREATMENTS: Found {queryset.count()} treatment plans with middleware tenant")
                return queryset
            
            # Fallback: try to get tenant from authenticated user
            if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
                print(f"🔍 DEBUG TREATMENTS: Using user cabinet: {self.request.user.cabinet.id} - {self.request.user.cabinet.name}")
                queryset = TreatmentPlan.objects.filter(cabinet=self.request.user.cabinet)
                print(f"🔍 DEBUG TREATMENTS: Found {queryset.count()} treatment plans with user cabinet")
                return queryset
            
            # If still no tenant found, check what's in the database
            print("🔍 DEBUG TREATMENTS: No tenant found, checking database...")
            all_treatments = TreatmentPlan.objects.all()
            print(f"🔍 DEBUG TREATMENTS: Total treatment plans in database: {all_treatments.count()}")
            
            if all_treatments.exists():
                for treatment in all_treatments[:5]:  # Show first 5 treatments
                    print(f"🔍 DEBUG TREATMENTS: Treatment {treatment.id}: cabinet={treatment.cabinet}")
            
            print("🔍 DEBUG TREATMENTS: Returning empty queryset")
            return TreatmentPlan.objects.none()
            
        except Exception as e:
            print(f"❌ ERROR TREATMENTS: Exception in get_queryset: {str(e)}")
            print(f"❌ ERROR TREATMENTS: Exception type: {type(e).__name__}")
            import traceback
            print(f"❌ ERROR TREATMENTS: Traceback: {traceback.format_exc()}")
            return TreatmentPlan.objects.none()

class TreatmentProcedureViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing treatment procedures
    """
    serializer_class = TreatmentProcedureSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        tenant = get_current_tenant()
        
        # If tenant is identified by middleware, use it
        if tenant:
            return TreatmentProcedure.objects.filter(cabinet=tenant)
        
        # Fallback: try to get tenant from authenticated user
        if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
            return TreatmentProcedure.objects.filter(cabinet=self.request.user.cabinet)
        
        # If still no tenant found, return empty queryset
        return TreatmentSession.objects.none()

class TreatmentSessionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing treatment sessions
    """
    serializer_class = TreatmentSessionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        tenant = get_current_tenant()
        
        # If tenant is identified by middleware, use it
        if tenant:
            return TreatmentSession.objects.filter(cabinet=tenant)
        
        # Fallback: try to get tenant from authenticated user
        if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
            return TreatmentSession.objects.filter(cabinet=self.request.user.cabinet)
        
        # If still no tenant found, return empty queryset
        return TreatmentProcedure.objects.none()

class PrescriptionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing prescriptions
    """
    serializer_class = PrescriptionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        tenant = get_current_tenant()
        
        # If tenant is identified by middleware, use it
        if tenant:
            return Prescription.objects.filter(cabinet=tenant)
        
        # Fallback: try to get tenant from authenticated user
        if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
            return Prescription.objects.filter(cabinet=self.request.user.cabinet)
        
        # If still no tenant found, return empty queryset
        return Prescription.objects.none()

class CCAMCodeViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing CCAM codes (read-only)
    """
    serializer_class = CCAMCodeSerializer
    permission_classes = [IsAuthenticated]
    queryset = CCAMCode.objects.filter(is_active=True)
