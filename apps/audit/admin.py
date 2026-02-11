"""
Admin configuration for Audit app
"""

from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.db.models import Count, Avg
from .models import AuditLog, AuditLogManager

try:
    from .models import AuditLog
    MONGODB_AVAILABLE = True
except ImportError:
    MONGODB_AVAILABLE = False
    # Fallback to Django models if MongoDB not available
    from .models import AuditLog


if MONGODB_AVAILABLE:
    # MongoDB admin configuration
    class AuditLogAdmin(admin.ModelAdmin):
        """Admin for MongoDB audit logs"""
        list_display = [
            'log_id', 'timestamp', 'log_level', 'user_name',
            'action_type', 'resource_type', 'risk_score',
            'security_flags', 'created_at'
        ]
        list_filter = [
            'log_level', 'action_type', 'action_category',
            'resource_type', 'user_type', 'risk_score',
            'created_at'
        ]
        search_fields = [
            'log_id', 'user_name', 'action_type', 'resource_id',
            'action_details', 'geolocation', 'device_info'
        ]
        ordering = ['-timestamp']
        
        # Read-only fields
        readonly_fields = [
            'id', 'log_id', 'timestamp', 'created_at', 'is_immutable'
        ]
        
        # No editing allowed for immutable logs
        def has_change_permission(self, request, obj=None):
            return False
        
        def has_delete_permission(self, request, obj=None):
            return False
        
        def has_add_permission(self, request):
            return False
        
        # Custom actions
        actions = ['view', 'export']
        
        def get_actions(self, request, obj=None):
            actions = []
            if 'view' in self.actions:
                actions.append('view')
            if 'export' in self.actions:
                actions.append('export')
            return actions
        
        def changelist_view(self, request, obj=None):
            return []
        
        def get_search_results(self, request, queryset):
            # Implement search functionality
            search_term = request.GET.get('q', '')
            if search_term:
                return queryset.filter(
                    models.Q(user_name__icontains=search_term) |
                    models.Q(action_type__icontains=search_term) |
                    models.Q(resource_id__icontains=search_term) |
                    models.Q(action_details__icontains=search_term)
                )
            return queryset
        
        # Custom get_queryset for permissions
        def get_queryset(self, request):
            queryset = super().get_queryset(request)
            
            # Filter based on user permissions
            user = request.user
            
            if user.user_type in ['LAND_OWNER', 'NOMINEE']:
                # Users can only see their own logs
                queryset = queryset.filter(user_id=str(user.id))
            
            elif user.user_type in ['VRO', 'TAHSILDAR']:
                # VROs see logs in their jurisdiction
                # Would need to implement jurisdiction filtering
                pass
            
            elif user.user_type in ['RDO']:
                # RDOs see logs in their jurisdiction
                # Would need to implement jurisdiction filtering
                pass
            
            elif user.user_type in ['ADMIN', 'VIGILANCE']:
                # Full access
                pass
            
            return queryset
        
        fieldsets = (
            (_('Basic Information'), {
                'fields': (
                    'log_id', 'timestamp', 'log_level', 'user_id',
                    'user_type', 'user_name', 'user_mobile'
                )
            }),
            (_('Action Details'), {
                'fields': (
                    'action_type', 'action_category', 'action_details',
                    'resource_type', 'resource_id', 'resource_data'
                )
            }),
            (_('System Information'), {
                'fields': (
                    'ip_address', 'user_agent', 'session_id',
                    'geolocation', 'device_info', 'risk_score'
                )
            }),
            (_('Workflow & Approval'), {
                'fields': (
                    'workflow_step', 'workflow_status', 'approval_chain'
                )
            }),
            (_('AI & Analytics'), {
                'fields': (
                    'ai_insights', 'alert_delivery_status',
                    'external_system_references'
                )
            }),
            (_('Compliance & Legal'), {
                'fields': (
                    'compliance_flags', 'legal_hold',
                    'data_retention_days'
                )
            }),
            (_('Technical Details'), {
                'fields': (
                    'execution_time_ms', 'database_queries',
                    'error_details', 'correlation_id',
                    'parent_log_id', 'tags'
                ),
                'classes': ('collapse',)
            }),
            (_('Timestamp'), {
                'fields': ('created_at',),
                'classes': ('collapse',)
            }),
        )
        
        def get_readonly_fields(self, request, obj=None):
            return self.readonly_fields

else:
    # Django ORM fallback admin configuration
    class AuditLogAdmin(admin.ModelAdmin):
        """Admin for Django ORM audit logs"""
        list_display = [
            'id', 'log_id', 'timestamp', 'log_level', 'user_name',
            'action_type', 'resource_type', 'risk_score',
            'security_flags', 'created_at'
        ]
        list_filter = [
            'log_level', 'action_type', 'action_category',
            'resource_type', 'user_type', 'risk_score',
            'created_at'
        ]
        search_fields = [
            'log_id', 'user_name', 'action_type', 'resource_id',
            'action_details', 'geolocation', 'device_info'
        ]
        ordering = ['-created_at']
        
        readonly_fields = [
            'id', 'log_id', 'timestamp', 'created_at', 'is_immutable'
        ]
        
        # No editing allowed for immutable logs
        def has_change_permission(self, request, obj=None):
            return False
        
        def has_delete_permission(self, request, obj=None):
            return False
        
        def has_add_permission(self, request):
            return False
        
        # Custom actions
        actions = ['view', 'export']
        
        def get_actions(self, request, obj=None):
            actions = []
            if 'view' in self.actions:
                actions.append('view')
            if 'export' in self.actions:
                actions.append('export')
            return actions
        
        def changelist_view(self, request, obj=None):
            return []
        
        def get_search_results(self, request, queryset):
            # Implement search functionality
            search_term = request.GET.get('q', '')
            if search_term:
                return queryset.filter(
                    models.Q(user_name__icontains=search_term) |
                    models.Q(action_type__icontains=search_term) |
                    models.Q(resource_id__icontains=search_term) |
                    models.Q(action_details__icontains=search_term)
                )
            return queryset
        
        # Custom get_queryset for permissions
        def get_queryset(self, request):
            queryset = super().get_queryset(request)
            
            # Filter based on user permissions
            user = request.user
            
            if user.user_type in ['LAND_OWNER', 'NOMINEE']:
                # Users can only see their own logs
                queryset = queryset.filter(user_id=str(user.id))
            
            elif user.user_type in ['VRO', 'TAHSILDAR']:
                # VROs see logs in their jurisdiction
                # Would need to implement jurisdiction filtering
                pass
            
            elif user.user_type in ['RDO']:
                # RDOs see logs in their jurisdiction
                # Would need to implement jurisdiction filtering
                pass
            
            elif user.user_type in ['ADMIN', 'VIGILANCE']:
                # Full access
                pass
            
            return queryset
        
        fieldsets = (
            (_('Basic Information'), {
                'fields': (
                    'id', 'log_id', 'timestamp', 'log_level', 'user_id',
                    'user_type', 'user_name', 'user_mobile'
                )
            }),
            (_('Action Details'), {
                'fields': (
                    'action_type', 'action_category', 'action_details',
                    'resource_type', 'resource_id', 'resource_data'
                )
            }),
            (_('System Information'), {
                'fields': (
                    'ip_address', 'user_agent', 'session_id',
                    'geolocation', 'device_info', 'risk_score'
                )
            }),
            (_('Workflow & Approval'), {
                'fields': (
                    'workflow_step', 'workflow_status', 'approval_chain'
                )
            }),
            (_('AI & Analytics'), {
                'fields': (
                    'ai_insights', 'alert_delivery_status',
                    'external_system_references'
                )
            }),
            (_('Compliance & Legal'), {
                'fields': (
                    'compliance_flags', 'legal_hold',
                    'data_retention_days'
                )
            }),
            (_('Technical Details'), {
                'fields': (
                    'execution_time_ms', 'database_queries',
                    'error_details', 'correlation_id',
                    'parent_log_id', 'tags'
                ),
                'classes': ('collapse',)
            }),
            (_('Timestamp'), {
                'fields': ('created_at',),
                'classes': ('collapse',)
            }),
        )
        
        def get_readonly_fields(self, request, obj=None):
            return self.readonly_fields


# Register admin based on availability
if MONGODB_AVAILABLE:
    # Don't register MongoDB models in Django admin
    pass
else:
    # Only register if AuditLog is a Django model
    if hasattr(AuditLog, '_meta'):
        admin.site.register(AuditLog, AuditLogAdmin)


class AuditSettingsAdmin(admin.ModelAdmin):
    """
    Admin for audit settings (admin only)
    """
    
    def has_permission(self, request):
        return request.user.user_type == 'ADMIN'
    
    def has_add_permission(self, request):
        return request.user.user_type == 'ADMIN'
    
    def has_change_permission(self, request, obj=None):
        return request.user.user_type == 'ADMIN'
    
    def has_delete_permission(self, request, obj=None):
        return request.user.user.user_type == 'ADMIN'
    
    def has_view_permission(self, request):
        return request.user.user_type == 'ADMIN'


# Register audit settings if model exists
try:
    from .models import AuditSettings
    admin.site.register(AuditSettings, AuditSettingsAdmin)
except ImportError:
    pass
