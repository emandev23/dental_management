from django.contrib import admin
from django.utils.html import format_html
from .models import Cabinet, AuditLog, SystemSettings

@admin.register(Cabinet)
class CabinetAdmin(admin.ModelAdmin):
    list_display = ['name', 'city', 'country', 'phone', 'email', 'is_active', 'created_at']
    list_filter = ['is_active', 'country', 'city', 'created_at']
    search_fields = ['name', 'city', 'email', 'phone']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'is_active')
        }),
        ('Contact Information', {
            'fields': ('address', 'city', 'postal_code', 'country', 'phone', 'email', 'website')
        }),
        ('Specialties & Settings', {
            'fields': ('specialties', 'business_hours', 'timezone', 'currency')
        }),
        ('System Information', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related()

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['action', 'model_name', 'object_repr', 'user', 'cabinet', 'timestamp', 'ip_address']
    list_filter = ['action', 'model_name', 'cabinet', 'timestamp']
    search_fields = ['object_repr', 'user__username', 'model_name']
    readonly_fields = ['id', 'timestamp', 'ip_address', 'user_agent']
    date_hierarchy = 'timestamp'
    
    fieldsets = (
        ('Action Details', {
            'fields': ('action', 'model_name', 'object_id', 'object_repr')
        }),
        ('User & Cabinet', {
            'fields': ('user', 'cabinet')
        }),
        ('Changes', {
            'fields': ('changes',)
        }),
        ('Access Information', {
            'fields': ('ip_address', 'user_agent', 'timestamp'),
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
        return False

@admin.register(SystemSettings)
class SystemSettingsAdmin(admin.ModelAdmin):
    list_display = ['cabinet', 'appointment_duration_default', 'email_notifications', 'sms_notifications', 'data_retention_years']
    list_filter = ['email_notifications', 'sms_notifications', 'data_retention_years']
    search_fields = ['cabinet__name']
    
    fieldsets = (
        ('Cabinet', {
            'fields': ('cabinet',)
        }),
        ('Appointment Settings', {
            'fields': ('appointment_duration_default', 'appointment_reminder_hours')
        }),
        ('Notification Settings', {
            'fields': ('email_notifications', 'sms_notifications')
        }),
        ('Security Settings', {
            'fields': ('session_timeout', 'max_login_attempts')
        }),
        ('Data Management', {
            'fields': ('data_retention_years',)
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('cabinet')
