"""
Admin configuration for Authentication app
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User, UserProfile, NomineeRelationship, RolePermission, UserSession, FailedLoginAttempt


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom User admin"""
    list_display = [
        'mobile_number', 'email', 'first_name', 'last_name', 
        'user_type', 'mobile_verified', 'is_active', 'created_at'
    ]
    list_filter = [
        'user_type', 'mobile_verified', 'is_active', 
        'is_kyc_verified', 'is_feature_phone_user', 'created_at'
    ]
    search_fields = ['mobile_number', 'email', 'first_name', 'last_name']
    ordering = ['-created_at']
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal info'), {
            'fields': ('first_name', 'last_name', 'email', 'mobile_number', 'alternative_mobile')
        }),
        (_('Government Info'), {
            'fields': ('user_type', 'employee_id', 'jurisdiction_code', 'office_address', 'designation'),
            'classes': ('collapse',)
        }),
        (_('Verification'), {
            'fields': ('mobile_verified', 'is_kyc_verified', 'aadhaar_number'),
            'classes': ('collapse',)
        }),
        (_('Security'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'failed_login_attempts', 
                      'account_locked_until', 'last_login_ip'),
            'classes': ('collapse',)
        }),
        (_('Important dates'), {
            'fields': ('last_login', 'date_joined', 'password_changed_at'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'mobile_number', 'email', 'password1', 'password2', 'user_type'),
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at', 'last_login', 'date_joined', 'password_changed_at']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('profile')


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """User Profile admin"""
    list_display = [
        'user', 'gender', 'pincode', 'preferred_language', 
        'has_smartphone', 'digital_literacy_level'
    ]
    list_filter = [
        'gender', 'preferred_language', 'has_smartphone', 
        'internet_access', 'digital_literacy_level'
    ]
    search_fields = [
        'user__first_name', 'user__last_name', 'user__mobile_number', 'pincode'
    ]
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (_('User'), {'fields': ('user',)}),
        (_('Personal Information'), {
            'fields': ('date_of_birth', 'gender')
        }),
        (_('Address'), {
            'fields': ('permanent_address', 'temporary_address', 'pincode')
        }),
        (_('Communication'), {
            'fields': ('preferred_language', 'sms_enabled', 'ivr_enabled', 'ussd_enabled')
        }),
        (_('Digital Literacy'), {
            'fields': ('has_smartphone', 'internet_access', 'digital_literacy_level')
        }),
        (_('Identification'), {
            'fields': ('pan_number', 'voter_id'),
            'classes': ('collapse',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(NomineeRelationship)
class NomineeRelationshipAdmin(admin.ModelAdmin):
    """Nominee Relationship admin"""
    list_display = [
        'land_owner', 'nominee', 'relationship_type', 
        'is_active', 'is_verified', 'created_at'
    ]
    list_filter = [
        'relationship_type', 'is_active', 'is_verified', 
        'can_consent_mutations', 'can_view_records', 'created_at'
    ]
    search_fields = [
        'land_owner__first_name', 'land_owner__mobile_number',
        'nominee__first_name', 'nominee__mobile_number'
    ]
    readonly_fields = ['created_at', 'updated_at', 'verification_date']
    
    fieldsets = (
        (_('Relationship'), {
            'fields': ('land_owner', 'nominee', 'relationship_type', 'relationship_description')
        }),
        (_('Permissions'), {
            'fields': ('can_consent_mutations', 'can_view_records', 'can_initiate_actions')
        }),
        (_('Verification'), {
            'fields': ('is_active', 'is_verified', 'verification_date', 'verified_by')
        }),
        (_('Documentation'), {
            'fields': ('nominee_proof_document', 'legal_document_number'),
            'classes': ('collapse',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at', 'expires_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    """Role Permission admin"""
    list_display = ['role', 'permission', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'created_at']
    search_fields = ['role', 'permission', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (_('Permission'), {
            'fields': ('role', 'permission', 'description', 'is_active')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    """User Session admin"""
    list_display = [
        'user', 'ip_address', 'device_type', 'is_active', 
        'is_suspicious', 'risk_score', 'last_activity'
    ]
    list_filter = [
        'device_type', 'is_active', 'is_suspicious', 
        'country', 'state', 'created_at'
    ]
    search_fields = [
        'user__first_name', 'user__mobile_number', 'ip_address', 'session_key'
    ]
    readonly_fields = [
        'session_key', 'user_agent', 'created_at', 'last_activity', 'logout_time'
    ]
    
    fieldsets = (
        (_('Session Info'), {
            'fields': ('user', 'session_key', 'ip_address', 'user_agent', 'device_type')
        }),
        (_('Location'), {
            'fields': ('country', 'state', 'city'),
            'classes': ('collapse',)
        }),
        (_('Status'), {
            'fields': ('is_active', 'is_suspicious', 'risk_score')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'last_activity', 'logout_time'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')


@admin.register(FailedLoginAttempt)
class FailedLoginAttemptAdmin(admin.ModelAdmin):
    """Failed Login Attempt admin"""
    list_display = [
        'username', 'ip_address', 'failure_reason', 
        'country', 'state', 'created_at'
    ]
    list_filter = [
        'failure_reason', 'country', 'state', 'created_at'
    ]
    search_fields = ['username', 'ip_address', 'user_agent']
    readonly_fields = ['created_at']
    
    fieldsets = (
        (_('Attempt Info'), {
            'fields': ('username', 'ip_address', 'failure_reason', 'user_agent')
        }),
        (_('Location'), {
            'fields': ('country', 'state'),
            'classes': ('collapse',)
        }),
        (_('Timestamp'), {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        return False  # Failed login attempts are created automatically
    
    def has_change_permission(self, request, obj=None):
        return False  # Failed login attempts should not be modified
