"""
Custom permissions for Audit app
"""

from rest_framework import permissions
from django.contrib.auth.models import AnonymousUser


class CanViewAuditLogs(permissions.BasePermission):
    """
    Permission to view audit logs
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Admin and vigilance have full access
        if user.user_type in ['ADMIN', 'VIGILANCE']:
            return True
        
        # RDO can view all logs in their jurisdiction
        if user.user_type == 'RDO':
            return True
        
        # Tahsildar can view logs in their jurisdiction
        if user.user_type == 'TAHSILDAR':
            return True
        
        # VRO can view logs in their jurisdiction
        if user.user_type == 'VRO':
            return True
        
        return False


class CanViewComplianceReports(permissions.BasePermission):
    """
    Permission to view compliance reports
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Only admin and vigilance can view compliance reports
        return user.user_type in ['ADMIN', 'VIGILANCE']


class CanExportAuditLogs(permissions.BasePermission):
    """
    Permission to export audit logs
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Only admin and vigilance can export logs
        return user.user_type in ['ADMIN', 'VIGILANCE']


class CanAccessUserActivity(permissions.BasePermission):
    """
    Permission to access user activity summaries
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Users can only access their own activity
        if user.user_type in ['LAND_OWNER', 'NOMINEE']:
            return True
        
        # Government officials can access activity in their jurisdiction
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            return True
        
        # Admin and vigilance have full access
        if user.user_type in ['ADMIN', 'VIGILANCE']:
            return True
        
        return False


class CanViewSystemStats(permissions.BasePermission):
    """
    Permission to view system statistics
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Only admin and vigilance can view system stats
        return user.user_type in ['ADMIN', 'VIGILANCE']


class HasAuditJurisdiction(permissions.BasePermission):
    """
    Check if user has jurisdiction-based access to audit logs
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Admin and vigilance have full access
        if user.user_type in ['ADMIN', 'VIGILANCE']:
            return True
        
        # Government officials have jurisdiction-based access
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            return True
        
        # Regular users can only access their own logs
        if user.user_type in ['LAND_OWNER', 'NOMINEE']:
            return True
        
        return False


class CanModifyAuditSettings(permissions.BasePermission):
    """
    Permission to modify audit settings (admin only)
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        return request.user.user_type == 'ADMIN'
