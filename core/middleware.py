from django.http import Http404
from django.conf import settings
from django.db import connection
from django.utils.deprecation import MiddlewareMixin
from .models import Cabinet
import threading

# Thread-local storage for current tenant
_thread_locals = threading.local()

def get_current_tenant():
    """Get the current tenant from thread-local storage"""
    return getattr(_thread_locals, 'tenant', None)

def set_current_tenant(tenant):
    """Set the current tenant in thread-local storage"""
    _thread_locals.tenant = tenant

class TenantMiddleware(MiddlewareMixin):
    """
    Middleware to handle multi-tenancy
    Identifies the cabinet from the request and sets it in thread-local storage
    """
    
    def process_request(self, request):
        """Process the request and identify the tenant"""
        tenant = self.get_tenant_from_request(request)
        
        if tenant:
            set_current_tenant(tenant)
            # Set the tenant in the request for easy access
            request.tenant = tenant
        else:
            # For non-tenant specific endpoints, allow the request to proceed
            # The views will handle tenant filtering as needed
            pass
    
    def get_tenant_from_request(self, request):
        """
        Extract tenant information from the request
        Can be from subdomain, header, or URL parameter
        """
        # Method 1: From subdomain
        host = request.get_host().split(':')[0]
        subdomain = host.split('.')[0]
        
        if subdomain and subdomain not in ['www', 'localhost', '127']:
            try:
                return Cabinet.objects.get(slug=subdomain, is_active=True)
            except Cabinet.DoesNotExist:
                pass
        
        # Method 2: From custom header
        tenant_header = request.headers.get('X-Cabinet-ID')
        if tenant_header:
            try:
                return Cabinet.objects.get(id=tenant_header, is_active=True)
            except Cabinet.DoesNotExist:
                pass
        
        # Method 3: From URL parameter
        tenant_param = request.GET.get('cabinet')
        if tenant_param:
            try:
                return Cabinet.objects.get(slug=tenant_param, is_active=True)
            except Cabinet.DoesNotExist:
                pass
        
        # Method 4: From session (for authenticated users)
        if request.user.is_authenticated and hasattr(request.user, 'cabinet'):
            return request.user.cabinet
        
        return None
    
    def is_public_endpoint(self, path):
        """Check if the endpoint is public (doesn't require tenant)"""
        public_paths = [
            '/auth/',
            '/admin/',
            '/api/auth/',
            '/api/docs/',
            '/health/',
            '/static/',
            '/media/',
        ]
        
        return any(path.startswith(public_path) for public_path in public_paths)
    
    def process_response(self, request, response):
        """Clean up thread-local storage after the request"""
        if hasattr(_thread_locals, 'tenant'):
            delattr(_thread_locals, 'tenant')
        return response

class TenantDatabaseMiddleware(MiddlewareMixin):
    """
    Middleware to handle database schema isolation for multi-tenancy
    This is an alternative approach using separate database schemas
    """
    
    def process_request(self, request):
        """Set the database schema based on the tenant"""
        tenant = getattr(request, 'tenant', None)
        
        if tenant:
            # Set the schema for this request
            with connection.cursor() as cursor:
                cursor.execute(f'SET search_path TO {tenant.slug}, public')
    
    def process_response(self, request, response):
        """Reset the database schema after the request"""
        with connection.cursor() as cursor:
            cursor.execute('SET search_path TO public')
        return response
