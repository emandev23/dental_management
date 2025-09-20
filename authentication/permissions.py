from rest_framework import permissions

class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object or admins to access it.
    """
    
    def has_object_permission(self, request, view, obj):
        # Admin users can access everything
        if request.user.is_superuser or request.user.is_admin:
            return True
        
        # Check if the object has a user attribute
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        # Check if the object is the user itself
        if hasattr(obj, 'id'):
            return obj.id == request.user.id
        
        return False

class IsCabinetMember(permissions.BasePermission):
    """
    Custom permission to only allow cabinet members to access objects.
    """
    
    def has_permission(self, request, view):
        # Admin users can access everything
        if request.user.is_superuser or request.user.is_admin:
            return True
        
        # Check if user is associated with a cabinet
        return hasattr(request.user, 'cabinet') and request.user.cabinet is not None
    
    def has_object_permission(self, request, view, obj):
        # Admin users can access everything
        if request.user.is_superuser or request.user.is_admin:
            return True
        
        # Check if user is associated with a cabinet
        if not hasattr(request.user, 'cabinet') or request.user.cabinet is None:
            return False
        
        # Check if the object belongs to the same cabinet
        if hasattr(obj, 'cabinet'):
            return obj.cabinet == request.user.cabinet
        
        return False

class IsStaffMember(permissions.BasePermission):
    """
    Custom permission to only allow staff members (not patients) to access objects.
    """
    
    def has_permission(self, request, view):
        # Admin users can access everything
        if request.user.is_superuser or request.user.is_admin:
            return True
        
        # Check if user is a staff member
        return request.user.is_staff_member

class IsDentist(permissions.BasePermission):
    """
    Custom permission to only allow dentists to access objects.
    """
    
    def has_permission(self, request, view):
        # Admin users can access everything
        if request.user.is_superuser or request.user.is_admin:
            return True
        
        # Check if user is a dentist
        return request.user.is_dentist

class IsSecretary(permissions.BasePermission):
    """
    Custom permission to only allow secretaries to access objects.
    """
    
    def has_permission(self, request, view):
        # Admin users can access everything
        if request.user.is_superuser or request.user.is_admin:
            return True
        
        # Check if user is a secretary
        return request.user.is_secretary

class IsAssistant(permissions.BasePermission):
    """
    Custom permission to only allow assistants to access objects.
    """
    
    def has_permission(self, request, view):
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return False
            
        # Admin users can access everything
        if request.user.is_superuser or request.user.is_admin:
            return True
        
        # Check if user is an assistant
        return request.user.is_assistant

class IsPatient(permissions.BasePermission):
    """
    Custom permission to only allow patients to access objects.
    """
    
    def has_permission(self, request, view):
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return False
            
        # Check if user is a patient
        return request.user.is_patient

class CanAccessPatients(permissions.BasePermission):
    """
    Custom permission to check if user can access patient records.
    """
    
    def has_permission(self, request, view):
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return False
            
        # Admin users can access everything
        if request.user.is_superuser or request.user.is_admin:
            return True
        
        # Check if user can access patients
        return request.user.can_access_patients()

class CanManageAppointments(permissions.BasePermission):
    """
    Custom permission to check if user can manage appointments.
    """
    
    def has_permission(self, request, view):
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return False
            
        # Admin users can access everything
        if request.user.is_superuser or request.user.is_admin:
            return True
        
        # Check if user can manage appointments
        return request.user.can_manage_appointments()

class CanManageTreatments(permissions.BasePermission):
    """
    Custom permission to check if user can manage treatments.
    """
    
    def has_permission(self, request, view):
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return False
            
        # Admin users can access everything
        if request.user.is_superuser or request.user.is_admin:
            return True
        
        # Check if user can manage treatments
        return request.user.can_manage_treatments()

class CanManageBilling(permissions.BasePermission):
    """
    Custom permission to check if user can manage billing.
    """
    
    def has_permission(self, request, view):
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return False
            
        # Admin users can access everything
        if request.user.is_superuser or request.user.is_admin:
            return True
        
        # Check if user can manage billing
        return request.user.can_manage_billing()

class CanManageUsers(permissions.BasePermission):
    """
    Custom permission to check if user can manage other users.
    """
    
    def has_permission(self, request, view):
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return False
            
        # Admin users can access everything
        if request.user.is_superuser or request.user.is_admin:
            return True
        
        # Check if user can manage users
        return request.user.can_manage_users()

class IsOwnerOrCabinetMember(permissions.BasePermission):
    """
    Custom permission to allow owners or cabinet members to access objects.
    """
    
    def has_object_permission(self, request, view, obj):
        # Admin users can access everything
        if request.user.is_superuser or request.user.is_admin:
            return True
        
        # Check if user is the owner
        if hasattr(obj, 'user') and obj.user == request.user:
            return True
        
        # Check if user is in the same cabinet
        if hasattr(obj, 'cabinet') and hasattr(request.user, 'cabinet'):
            return obj.cabinet == request.user.cabinet
        
        return False

class IsAdminOrSuperUser(permissions.BasePermission):
    """
    Custom permission to only allow admins and superusers to access objects.
    """
    
    def has_permission(self, request, view):
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return False
            
        # Allow superusers and admins
        return request.user.is_superuser or request.user.is_admin
    
    def has_object_permission(self, request, view, obj):
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return False
            
        # Superusers can access everything
        if request.user.is_superuser:
            return True
        
        # Admins can access users in their cabinet
        if request.user.is_admin and hasattr(request.user, 'cabinet') and request.user.cabinet:
            if hasattr(obj, 'cabinet'):
                return obj.cabinet == request.user.cabinet
            # If object doesn't have cabinet, admin can still access it
            return True
        
        return False

class CanManageUsersInCabinet(permissions.BasePermission):
    """
    Custom permission to allow admins to manage users within their cabinet.
    """
    
    def has_permission(self, request, view):
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return False
            
        # Superusers can manage all users
        if request.user.is_superuser:
            return True
        
        # Admins can manage users in their cabinet
        if request.user.is_admin and hasattr(request.user, 'cabinet') and request.user.cabinet:
            return True
        
        return False
    
    def has_object_permission(self, request, view, obj):
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return False
            
        # Superusers can manage all users
        if request.user.is_superuser:
            return True
        
        # Admins can manage users in their cabinet
        if request.user.is_admin and hasattr(request.user, 'cabinet') and request.user.cabinet:
            if hasattr(obj, 'cabinet'):
                return obj.cabinet == request.user.cabinet
            # If object doesn't have cabinet, admin can still manage it
            return True
        
        return False