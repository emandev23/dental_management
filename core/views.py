from django.http import JsonResponse
from django.views.generic import ListView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db import connection
from django.conf import settings
import psutil
import platform
from .models import Cabinet, SystemSettings
from .serializers import CabinetSerializer, SystemSettingsSerializer

def health_check(request):
    """Basic health check endpoint"""
    return JsonResponse({
        'status': 'healthy',
        'timestamp': '2024-01-01T00:00:00Z',
        'service': 'dental-management-api'
    })

def database_health_check(request):
    """Database health check endpoint"""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        
        return JsonResponse({
            'status': 'healthy',
            'database': 'connected',
            'timestamp': '2024-01-01T00:00:00Z'
        })
    except Exception as e:
        return JsonResponse({
            'status': 'unhealthy',
            'database': 'disconnected',
            'error': str(e),
            'timestamp': '2024-01-01T00:00:00Z'
        }, status=500)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def system_info(request):
    """Get system information"""
    info = {
        'python_version': platform.python_version(),
        'django_version': '4.2.23',
        'platform': platform.platform(),
        'cpu_count': psutil.cpu_count(),
        'memory_total': psutil.virtual_memory().total,
        'memory_available': psutil.virtual_memory().available,
        'disk_usage': psutil.disk_usage('/').percent,
    }
    return Response(info)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def system_stats(request):
    """Get system statistics"""
    try:
        with connection.cursor() as cursor:
            # Get cabinet count
            cursor.execute("SELECT COUNT(*) FROM core_cabinet")
            cabinet_count = cursor.fetchone()[0]
            
            # Get user count
            cursor.execute("SELECT COUNT(*) FROM authentication_user")
            user_count = cursor.fetchone()[0]
            
            # Get patient count
            cursor.execute("SELECT COUNT(*) FROM patients_patient")
            patient_count = cursor.fetchone()[0]
            
            # Get appointment count
            cursor.execute("SELECT COUNT(*) FROM appointments_appointment")
            appointment_count = cursor.fetchone()[0]
        
        stats = {
            'cabinets': cabinet_count,
            'users': user_count,
            'patients': patient_count,
            'appointments': appointment_count,
        }
        return Response(stats)
    except Exception as e:
        return Response({
            'error': 'Failed to retrieve system statistics',
            'details': str(e)
        }, status=500)

# Cabinet Management Views
class CabinetListView(generics.ListCreateAPIView):
    """List and create cabinets"""
    queryset = Cabinet.objects.all()
    serializer_class = CabinetSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter cabinets based on user permissions"""
        user = self.request.user
        if user.is_superuser:
            return Cabinet.objects.all()
        elif hasattr(user, 'cabinet'):
            return Cabinet.objects.filter(id=user.cabinet.id)
        return Cabinet.objects.none()

class CabinetDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, and delete a cabinet"""
    queryset = Cabinet.objects.all()
    serializer_class = CabinetSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'pk'
    
    def get_queryset(self):
        """Filter cabinets based on user permissions"""
        user = self.request.user
        if user.is_superuser:
            return Cabinet.objects.all()
        elif hasattr(user, 'cabinet'):
            return Cabinet.objects.filter(id=user.cabinet.id)
        return Cabinet.objects.none()

class CabinetSettingsView(generics.RetrieveUpdateAPIView):
    """Retrieve and update cabinet system settings"""
    serializer_class = SystemSettingsSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        """Get cabinet settings for the current user's cabinet"""
        user = self.request.user
        if user.is_superuser:
            cabinet_id = self.kwargs.get('pk')
            cabinet = Cabinet.objects.get(id=cabinet_id)
        elif hasattr(user, 'cabinet'):
            cabinet = user.cabinet
        else:
            raise permissions.PermissionDenied("User not associated with any cabinet")
        
        settings, created = SystemSettings.objects.get_or_create(cabinet=cabinet)
        return settings
