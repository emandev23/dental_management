from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404

from .models import Appointment, TimeSlot, AppointmentReminder, WaitingList
from .serializers import (
    AppointmentSerializer, TimeSlotSerializer, 
    AppointmentReminderSerializer, WaitingListSerializer
)
from core.middleware import get_current_tenant

class AppointmentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing appointments
    """
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        try:
            print(f"🔍 DEBUG APPOINTMENTS: Starting get_queryset")
            print(f"🔍 DEBUG APPOINTMENTS: Current user: {self.request.user}")
            print(f"🔍 DEBUG APPOINTMENTS: User authenticated: {self.request.user.is_authenticated}")
            
            if self.request.user.is_authenticated:
                print(f"🔍 DEBUG APPOINTMENTS: User ID: {self.request.user.id}")
                print(f"🔍 DEBUG APPOINTMENTS: User email: {self.request.user.email}")
                print(f"🔍 DEBUG APPOINTMENTS: User role: {getattr(self.request.user, 'role', 'No role')}")
                print(f"🔍 DEBUG APPOINTMENTS: User cabinet: {getattr(self.request.user, 'cabinet', 'No cabinet')}")
                if hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
                    print(f"🔍 DEBUG APPOINTMENTS: Cabinet ID: {self.request.user.cabinet.id}")
                    print(f"🔍 DEBUG APPOINTMENTS: Cabinet name: {self.request.user.cabinet.name}")
            
            tenant = get_current_tenant()
            print(f"🔍 DEBUG APPOINTMENTS: Middleware tenant: {tenant}")
            
            # If tenant is identified by middleware, use it
            if tenant:
                print(f"🔍 DEBUG APPOINTMENTS: Using middleware tenant: {tenant.id} - {tenant.name}")
                queryset = Appointment.objects.filter(cabinet=tenant)
                print(f"🔍 DEBUG APPOINTMENTS: Found {queryset.count()} appointments with middleware tenant")
                return queryset
            
            # Fallback: try to get tenant from authenticated user
            if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
                print(f"🔍 DEBUG APPOINTMENTS: Using user cabinet: {self.request.user.cabinet.id} - {self.request.user.cabinet.name}")
                queryset = Appointment.objects.filter(cabinet=self.request.user.cabinet)
                print(f"🔍 DEBUG APPOINTMENTS: Found {queryset.count()} appointments with user cabinet")
                return queryset
            
            # If still no tenant found, check what's in the database
            print("🔍 DEBUG APPOINTMENTS: No tenant found, checking database...")
            all_appointments = Appointment.objects.all()
            print(f"🔍 DEBUG APPOINTMENTS: Total appointments in database: {all_appointments.count()}")
            
            if all_appointments.exists():
                for apt in all_appointments[:5]:  # Show first 5 appointments
                    print(f"🔍 DEBUG APPOINTMENTS: Appointment {apt.id}: cabinet={apt.cabinet}, patient={apt.patient}")
            
            print("🔍 DEBUG APPOINTMENTS: Returning empty queryset")
            return Appointment.objects.none()
            
        except Exception as e:
            print(f"❌ ERROR APPOINTMENTS: Exception in get_queryset: {str(e)}")
            print(f"❌ ERROR APPOINTMENTS: Exception type: {type(e).__name__}")
            import traceback
            print(f"❌ ERROR APPOINTMENTS: Traceback: {traceback.format_exc()}")
            return Appointment.objects.none()

class TimeSlotViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing time slots
    """
    serializer_class = TimeSlotSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        tenant = get_current_tenant()
        
        # If tenant is identified by middleware, use it
        if tenant:
            return TimeSlot.objects.filter(cabinet=tenant)
        
        # Fallback: try to get tenant from authenticated user
        if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
            return TimeSlot.objects.filter(cabinet=self.request.user.cabinet)
        
        # If still no tenant found, return empty queryset
        return TimeSlot.objects.none()

class AppointmentReminderViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing appointment reminders
    """
    serializer_class = AppointmentReminderSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        tenant = get_current_tenant()
        
        # If tenant is identified by middleware, use it
        if tenant:
            return AppointmentReminder.objects.filter(cabinet=tenant)
        
        # Fallback: try to get tenant from authenticated user
        if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
            return AppointmentReminder.objects.filter(cabinet=self.request.user.cabinet)
        
        # If still no tenant found, return empty queryset
        return AppointmentReminder.objects.none()

class WaitingListViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing waiting list
    """
    serializer_class = WaitingListSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        tenant = get_current_tenant()
        
        # If tenant is identified by middleware, use it
        if tenant:
            return WaitingList.objects.filter(cabinet=tenant)
        
        # Fallback: try to get tenant from authenticated user
        if self.request.user.is_authenticated and hasattr(self.request.user, 'cabinet') and self.request.user.cabinet:
            return WaitingList.objects.filter(cabinet=self.request.user.cabinet)
        
        # If still no tenant found, return empty queryset
        return WaitingList.objects.none()
