from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import User, UserProfile, UserSession

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'cabinet', 'is_active', 'is_verified', 'created_at']
    list_filter = ['role', 'is_active', 'is_verified', 'cabinet', 'created_at']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'phone_number']
    readonly_fields = ['id', 'created_at', 'updated_at', 'last_login_ip', 'failed_login_attempts']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('username', 'password', 'first_name', 'last_name', 'email')
        }),
        ('Role & Cabinet', {
            'fields': ('role', 'cabinet')
        }),
        ('Personal Information', {
            'fields': ('phone_number', 'date_of_birth', 'gender')
        }),
        ('Professional Information', {
            'fields': ('license_number', 'specialties', 'education', 'experience_years'),
            'classes': ('collapse',)
        }),
        ('Status & Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'is_verified', 'groups', 'user_permissions')
        }),
        ('Security Information', {
            'fields': ('last_login_ip', 'failed_login_attempts', 'locked_until'),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        ('Basic Information', {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2', 'email', 'first_name', 'last_name'),
        }),
        ('Role & Cabinet', {
            'classes': ('wide',),
            'fields': ('role', 'cabinet'),
        }),
        ('Status & Permissions', {
            'classes': ('wide',),
            'fields': ('is_active', 'is_staff', 'is_superuser'),
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('cabinet')
    
    def get_list_display(self, request):
        if request.user.is_superuser:
            return ['username', 'email', 'first_name', 'last_name', 'role', 'cabinet', 'is_active', 'is_verified', 'created_at']
        return ['username', 'email', 'first_name', 'last_name', 'role', 'is_active', 'is_verified', 'created_at']
    
    def get_fieldsets(self, request, obj=None):
        if request.user.is_superuser:
            return super().get_fieldsets(request, obj)
        
        # Non-superusers see limited fields
        return (
            ('Basic Information', {
                'fields': ('username', 'first_name', 'last_name', 'email')
            }),
            ('Role & Cabinet', {
                'fields': ('role', 'cabinet')
            }),
            ('Personal Information', {
                'fields': ('phone_number', 'date_of_birth', 'gender')
            }),
            ('Status', {
                'fields': ('is_active', 'is_verified')
            }),
        )

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'emergency_contact_name', 'emergency_contact_phone', 'city', 'country', 'cabinet']
    list_filter = ['country', 'city', 'cabinet', 'preferred_language']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'emergency_contact_name']
    readonly_fields = ['cabinet', 'created_at', 'updated_at']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'cabinet')
        }),
        ('Emergency Contact', {
            'fields': ('emergency_contact_name', 'emergency_contact_phone', 'emergency_contact_relationship')
        }),
        ('Address Information', {
            'fields': ('address', 'city', 'postal_code', 'country')
        }),
        ('Preferences', {
            'fields': ('preferred_language', 'communication_preferences')
        }),
        ('Medical Information', {
            'fields': ('blood_type', 'allergies', 'medical_conditions', 'medications'),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'cabinet')
    
    def has_add_permission(self, request):
        return request.user.is_superuser
    
    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'session_key', 'ip_address', 'is_active', 'last_activity', 'expires_at', 'cabinet']
    list_filter = ['is_active', 'cabinet', 'last_activity', 'expires_at']
    search_fields = ['user__username', 'session_key', 'ip_address']
    readonly_fields = ['id', 'session_key', 'ip_address', 'user_agent', 'created_at', 'last_activity']
    date_hierarchy = 'last_activity'
    
    fieldsets = (
        ('Session Information', {
            'fields': ('user', 'session_key', 'cabinet')
        }),
        ('Access Details', {
            'fields': ('ip_address', 'user_agent')
        }),
        ('Status & Timing', {
            'fields': ('is_active', 'last_activity', 'expires_at')
        }),
        ('System Information', {
            'fields': ('id', 'created_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'cabinet')
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
    
    def get_actions(self, request):
        actions = super().get_actions(request)
        if 'delete_selected' not in actions:
            actions['delete_selected'] = self.get_action('delete_selected')
        return actions
