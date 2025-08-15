from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Avg
from django.utils import timezone
from datetime import timedelta
from .models import Patient, MedicalHistory, Insurance, PatientConsent
from .serializers import (
    PatientSerializer, PatientDetailSerializer, PatientSearchSerializer,
    MedicalHistorySerializer, InsuranceSerializer, PatientConsentSerializer
)
from authentication.permissions import CanAccessPatients, IsOwnerOrCabinetMember
from core.middleware import get_current_tenant

class PatientListView(generics.ListCreateAPIView):
    """List and create patients"""
    serializer_class = PatientSerializer
    permission_classes = [CanAccessPatients]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['gender', 'is_active', 'is_verified', 'city', 'country']
    search_fields = ['first_name', 'last_name', 'patient_number', 'phone_number', 'email']
    ordering_fields = ['first_name', 'last_name', 'created_at', 'date_of_birth']
    ordering = ['last_name', 'first_name']
    
    def get_queryset(self):
        """Filter patients by current tenant"""
        try:
            print(f"🔍 DEBUG PATIENTS: Starting get_queryset")
            print(f"🔍 DEBUG PATIENTS: Current user: {self.request.user}")
            print(f"🔍 DEBUG PATIENTS: User authenticated: {self.request.user.is_authenticated}")
            
            if self.request.user.is_authenticated:
                print(f"🔍 DEBUG PATIENTS: User ID: {self.request.user.id}")
                print(f"🔍 DEBUG PATIENTS: User email: {self.request.user.email}")
                print(f"🔍 DEBUG PATIENTS: User role: {getattr(self.request.user, 'role', 'No role')}")
                print(f"🔍 DEBUG PATIENTS: User cabinet: {getattr(self.request.user, 'cabinet', 'No cabinet')}")
                if hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
                    print(f"🔍 DEBUG PATIENTS: Cabinet ID: {self.request.user.cabinet.id}")
                    print(f"🔍 DEBUG PATIENTS: Cabinet name: {self.request.user.cabinet.name}")
            
            tenant = get_current_tenant()
            print(f"🔍 DEBUG PATIENTS: Middleware tenant: {tenant}")
            
            # If tenant is identified by middleware, use it
            if tenant:
                print(f"🔍 DEBUG PATIENTS: Using middleware tenant: {tenant.id} - {tenant.name}")
                queryset = Patient.objects.filter(cabinet=tenant).select_related('user')
                print(f"🔍 DEBUG PATIENTS: Found {queryset.count()} patients with middleware tenant")
                return queryset
            
            # Fallback: try to get tenant from authenticated user
            if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
                print(f"🔍 DEBUG PATIENTS: Using user cabinet: {self.request.user.cabinet.id} - {self.request.user.cabinet.name}")
                queryset = Patient.objects.filter(cabinet=self.request.user.cabinet).select_related('user')
                print(f"🔍 DEBUG PATIENTS: Found {queryset.count()} patients with user cabinet")
                return queryset
            
            # If still no tenant found, check what's in the database
            print("🔍 DEBUG PATIENTS: No tenant found, checking database...")
            all_patients = Patient.objects.all()
            print(f"🔍 DEBUG PATIENTS: Total patients in database: {all_patients.count()}")
            
            if all_patients.exists():
                for patient in all_patients[:5]:  # Show first 5 patients
                    print(f"🔍 DEBUG PATIENTS: Patient {patient.id}: {patient.first_name} {patient.last_name}, cabinet={patient.cabinet}")
            
            print("🔍 DEBUG PATIENTS: Returning empty queryset")
            return Patient.objects.none()
            
        except Exception as e:
            print(f"❌ ERROR PATIENTS: Exception in get_queryset: {str(e)}")
            print(f"❌ ERROR PATIENTS: Exception type: {type(e).__name__}")
            import traceback
            print(f"❌ ERROR PATIENTS: Traceback: {traceback.format_exc()}")
            return Patient.objects.none()
    
    def perform_create(self, serializer):
        """Set the cabinet when creating a patient"""
        tenant = get_current_tenant()
        
        # If tenant is identified by middleware, use it
        if tenant:
            serializer.save(cabinet=tenant)
            return
        
        # Fallback: try to get tenant from authenticated user
        if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
            serializer.save(cabinet=self.request.user.cabinet)
            return
        
        # If still no tenant found, try to get the first available cabinet
        from core.models import Cabinet
        try:
            cabinet = Cabinet.objects.filter(is_active=True).first()
            if cabinet:
                serializer.save(cabinet=cabinet)
                return
        except Exception:
            pass
        
        # If still no cabinet found, raise an error
        raise PermissionDenied("No cabinet associated with request. Please ensure you are associated with a dental cabinet.")

class PatientDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Get, update, and delete patient information"""
    serializer_class = PatientDetailSerializer
    permission_classes = [CanAccessPatients, IsOwnerOrCabinetMember]
    lookup_field = 'pk'
    
    def get_queryset(self):
        """Filter patients by current tenant"""
        tenant = get_current_tenant()
        
        # If tenant is identified by middleware, use it
        if tenant:
            return Patient.objects.filter(cabinet=tenant).select_related('user')
        
        # Fallback: try to get tenant from authenticated user
        if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
            return Patient.objects.filter(cabinet=self.request.user.cabinet).select_related('user')
        
        return Patient.objects.none()

class PatientSearchView(generics.ListAPIView):
    """Advanced patient search"""
    serializer_class = PatientSearchSerializer
    permission_classes = [CanAccessPatients]
    
    def get_queryset(self):
        """Perform advanced search with multiple criteria"""
        tenant = get_current_tenant()
        if not tenant:
            return Patient.objects.none()
        
        queryset = Patient.objects.filter(cabinet=tenant)
        
        # Get search parameters
        query = self.request.query_params.get('q', '')
        age_min = self.request.query_params.get('age_min')
        age_max = self.request.query_params.get('age_max')
        has_insurance = self.request.query_params.get('has_insurance')
        last_visit = self.request.query_params.get('last_visit')
        
        # Text search
        if query:
            queryset = queryset.filter(
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query) |
                Q(patient_number__icontains=query) |
                Q(phone_number__icontains=query) |
                Q(email__icontains=query)
            )
        
        # Age filtering
        if age_min or age_max:
            today = timezone.now().date()
            if age_min:
                max_date = today - timedelta(days=int(age_min) * 365)
                queryset = queryset.filter(date_of_birth__lte=max_date)
            if age_max:
                min_date = today - timedelta(days=int(age_max) * 365)
                queryset = queryset.filter(date_of_birth__gte=min_date)
        
        # Insurance filtering
        if has_insurance:
            if has_insurance.lower() == 'true':
                queryset = queryset.filter(insurance_records__is_active=True).distinct()
            elif has_insurance.lower() == 'false':
                queryset = queryset.exclude(insurance_records__is_active=True)
        
        # Last visit filtering
        if last_visit:
            days_ago = int(last_visit)
            cutoff_date = today - timedelta(days=days_ago)
            queryset = queryset.filter(
                appointments__appointment_date__gte=cutoff_date
            ).distinct()
        
        return queryset.select_related('user')

class PatientMedicalHistoryView(generics.ListCreateAPIView):
    """List and create medical history for a patient"""
    serializer_class = MedicalHistorySerializer
    permission_classes = [CanAccessPatients, IsOwnerOrCabinetMember]
    
    def get_queryset(self):
        """Get medical history for specific patient"""
        patient_id = self.kwargs.get('pk')
        tenant = get_current_tenant()
        if tenant:
            return MedicalHistory.objects.filter(
                cabinet=tenant,
                patient_id=patient_id
            ).select_related('patient', 'treating_dentist')
        return MedicalHistory.objects.none()
    
    def perform_create(self, serializer):
        """Set the cabinet and patient when creating medical history"""
        tenant = get_current_tenant()
        patient_id = self.kwargs.get('pk')
        if tenant:
            serializer.save(
                cabinet=tenant,
                patient_id=patient_id,
                treating_dentist=self.request.user
            )
        else:
            raise permissions.PermissionDenied("No cabinet associated with request")

class MedicalHistoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Get, update, and delete medical history records"""
    serializer_class = MedicalHistorySerializer
    permission_classes = [CanAccessPatients, IsOwnerOrCabinetMember]
    lookup_field = 'pk'
    
    def get_queryset(self):
        """Filter medical history by current tenant"""
        tenant = get_current_tenant()
        if tenant:
            return MedicalHistory.objects.filter(cabinet=tenant).select_related('patient', 'treating_dentist')
        return MedicalHistory.objects.none()

class PatientInsuranceView(generics.ListCreateAPIView):
    """List and create insurance records for a patient"""
    serializer_class = InsuranceSerializer
    permission_classes = [CanAccessPatients, IsOwnerOrCabinetMember]
    
    def get_queryset(self):
        """Get insurance records for specific patient"""
        patient_id = self.kwargs.get('pk')
        tenant = get_current_tenant()
        if tenant:
            return Insurance.objects.filter(
                cabinet=tenant,
                patient_id=patient_id
            ).select_related('patient')
        return Insurance.objects.none()
    
    def perform_create(self, serializer):
        """Set the cabinet and patient when creating insurance records"""
        tenant = get_current_tenant()
        patient_id = self.kwargs.get('pk')
        if tenant:
            serializer.save(
                cabinet=tenant,
                patient_id=patient_id
            )
        else:
            raise permissions.PermissionDenied("No cabinet associated with request")

class InsuranceDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Get, update, and delete insurance records"""
    serializer_class = InsuranceSerializer
    permission_classes = [CanAccessPatients, IsOwnerOrCabinetMember]
    lookup_field = 'pk'
    
    def get_queryset(self):
        """Filter insurance records by current tenant"""
        tenant = get_current_tenant()
        if tenant:
            return Insurance.objects.filter(cabinet=tenant).select_related('patient')
        return Insurance.objects.none()

class PatientConsentView(generics.ListCreateAPIView):
    """List and create consent records for a patient"""
    serializer_class = PatientConsentSerializer
    permission_classes = [CanAccessPatients, IsOwnerOrCabinetMember]
    
    def get_queryset(self):
        """Get consent records for specific patient"""
        patient_id = self.kwargs.get('pk')
        tenant = get_current_tenant()
        if tenant:
            return PatientConsent.objects.filter(
                cabinet=tenant,
                patient_id=patient_id
            ).select_related('patient')
        return PatientConsent.objects.none()
    
    def perform_create(self, serializer):
        """Set the cabinet and patient when creating consent records"""
        tenant = get_current_tenant()
        patient_id = self.kwargs.get('pk')
        if tenant:
            serializer.save(
                cabinet=tenant,
                patient_id=patient_id
            )
        else:
            raise permissions.PermissionDenied("No cabinet associated with request")

class ConsentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Get, update, and delete consent records"""
    serializer_class = PatientConsentSerializer
    permission_classes = [CanAccessPatients, IsOwnerOrCabinetMember]
    lookup_field = 'pk'
    
    def get_queryset(self):
        """Filter consent records by current tenant"""
        tenant = get_current_tenant()
        if tenant:
            return PatientConsent.objects.filter(cabinet=tenant).select_related('patient')
        return PatientConsent.objects.none()

class PatientStatsView(generics.GenericAPIView):
    """Get patient statistics for the cabinet"""
    permission_classes = [CanAccessPatients]
    
    def get(self, request):
        """Return patient statistics"""
        tenant = get_current_tenant()
        if not tenant:
            return Response({'error': 'No cabinet associated with request'}, status=400)
        
        # Calculate statistics
        total_patients = Patient.objects.filter(cabinet=tenant).count()
        active_patients = Patient.objects.filter(cabinet=tenant, is_active=True).count()
        verified_patients = Patient.objects.filter(cabinet=tenant, is_verified=True).count()
        
        # Gender distribution
        gender_stats = Patient.objects.filter(cabinet=tenant).values('gender').annotate(
            count=Count('id')
        )
        
        # Age distribution
        today = timezone.now().date()
        age_groups = {
            '0-17': Patient.objects.filter(
                cabinet=tenant,
                date_of_birth__gte=today - timedelta(days=18*365)
            ).count(),
            '18-30': Patient.objects.filter(
                cabinet=tenant,
                date_of_birth__lt=today - timedelta(days=18*365),
                date_of_birth__gte=today - timedelta(days=31*365)
            ).count(),
            '31-50': Patient.objects.filter(
                cabinet=tenant,
                date_of_birth__lt=today - timedelta(days=31*365),
                date_of_birth__gte=today - timedelta(days=51*365)
            ).count(),
            '51+': Patient.objects.filter(
                cabinet=tenant,
                date_of_birth__lt=today - timedelta(days=51*365)
            ).count(),
        }
        
        # Insurance coverage
        insured_patients = Patient.objects.filter(
            cabinet=tenant,
            insurance_records__is_active=True
        ).distinct().count()
        
        stats = {
            'total_patients': total_patients,
            'active_patients': active_patients,
            'verified_patients': verified_patients,
            'gender_distribution': list(gender_stats),
            'age_distribution': age_groups,
            'insured_patients': insured_patients,
            'insurance_coverage_percentage': round((insured_patients / total_patients * 100) if total_patients > 0 else 0, 2)
        }
        
        return Response(stats)

class PatientIndividualStatsView(generics.GenericAPIView):
    """Get individual patient statistics"""
    permission_classes = [CanAccessPatients, IsOwnerOrCabinetMember]
    
    def get(self, request, pk):
        """Return statistics for a specific patient"""
        tenant = get_current_tenant()
        if not tenant:
            return Response({'error': 'No cabinet associated with request'}, status=400)
        
        patient = get_object_or_404(Patient, id=pk, cabinet=tenant)
        
        # Calculate patient-specific statistics
        total_appointments = patient.appointments.count()
        completed_appointments = patient.appointments.filter(status='COMPLETED').count()
        upcoming_appointments = patient.appointments.filter(status='SCHEDULED').count()
        
        total_treatments = patient.treatment_plans.count()
        active_treatments = patient.treatment_plans.filter(status='IN_PROGRESS').count()
        
        total_invoices = patient.invoices.count()
        paid_invoices = patient.invoices.filter(status='PAID').count()
        outstanding_balance = sum(invoice.get_balance_due() for invoice in patient.invoices.all())
        
        # Last visit
        last_appointment = patient.appointments.filter(
            status='COMPLETED'
        ).order_by('-appointment_date').first()
        
        last_visit = last_appointment.appointment_date if last_appointment else None
        
        stats = {
            'patient_id': str(patient.id),
            'patient_name': patient.full_name,
            'appointments': {
                'total': total_appointments,
                'completed': completed_appointments,
                'upcoming': upcoming_appointments,
                'last_visit': last_visit
            },
            'treatments': {
                'total': total_treatments,
                'active': active_treatments
            },
            'financial': {
                'total_invoices': total_invoices,
                'paid_invoices': paid_invoices,
                'outstanding_balance': float(outstanding_balance)
            }
        }
        
        return Response(stats)
