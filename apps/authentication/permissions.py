"""
Custom permissions for role-based access control
"""

from rest_framework import permissions
from django.contrib.auth.models import AnonymousUser


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    """
    
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request,
        # so we'll always allow GET, HEAD or OPTIONS requests.
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to the owner of the object
        return obj.user == request.user


class IsGovernmentOfficial(permissions.BasePermission):
    """
    Custom permission to only allow government officials
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        official_roles = ['VRO', 'TAHSILDAR', 'RDO', 'VIGILANCE', 'ADMIN']
        return request.user.user_type in official_roles


class IsVigilanceOrAdmin(permissions.BasePermission):
    """
    Custom permission to only allow vigilance officers or admins
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        return request.user.user_type in ['VIGILANCE', 'ADMIN']


class IsLandOwnerOrNominee(permissions.BasePermission):
    """
    Custom permission to only allow land owners or nominees
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        return request.user.user_type in ['LAND_OWNER', 'NOMINEE']


class CanInitiateMutation(permissions.BasePermission):
    """
    Custom permission to only allow users who can initiate mutations
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        return request.user.can_perform_action('initiate_mutation')


class CanApproveMutation(permissions.BasePermission):
    """
    Custom permission to only allow users who can approve mutations
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        return request.user.can_perform_action('approve_mutation')


class CanBlockRecords(permissions.BasePermission):
    """
    Custom permission to only allow users who can block records
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        return request.user.can_perform_action('block_records')


class CanViewAuditLogs(permissions.BasePermission):
    """
    Custom permission to only allow users who can view audit logs
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        return request.user.can_perform_action('view_all_audit_logs')


class HasRolePermission(permissions.BasePermission):
    """
    Dynamic permission based on required action
    """
    
    def __init__(self, required_action):
        self.required_action = required_action
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        return request.user.can_perform_action(self.required_action)


class IsVerifiedUser(permissions.BasePermission):
    """
    Custom permission to only allow verified users
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        return request.user.mobile_verified and request.user.is_active


class IsAccountNotLocked(permissions.BasePermission):
    """
    Custom permission to check if account is not locked
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        return not request.user.is_account_locked()


class HasJurisdictionAccess(permissions.BasePermission):
    """
    Custom permission to check jurisdiction-based access
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Admin and vigilance have full access
        if request.user.user_type in ['ADMIN', 'VIGILANCE']:
            return True
        
        # For other roles, jurisdiction is checked at object level
        return True
    
    def has_object_permission(self, request, view, obj):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Admin and vigilance have full access
        if request.user.user_type in ['ADMIN', 'VIGILANCE']:
            return True
        
        # Land owners can only access their own records
        if request.user.user_type == 'LAND_OWNER':
            return hasattr(obj, 'owner') and obj.owner == request.user
        
        # Nominees can only access nominated records
        if request.user.user_type == 'NOMINEE':
            return hasattr(obj, 'nominee_relationships') and \
                   obj.nominee_relationships.filter(nominee=request.user, is_active=True).exists()
        
        # Government officials have jurisdiction-based access
        if hasattr(obj, 'get_jurisdiction_data'):
            jurisdiction_data = obj.get_jurisdiction_data()
            user_filter = request.user.get_jurisdiction_filter()
            
            # Check if object's jurisdiction matches user's jurisdiction
            for key, value in user_filter.items():
                if jurisdiction_data.get(key) != value:
                    return False
            
            return True
        
        return False


class IsOwnerOrNomineeOrOfficial(permissions.BasePermission):
    """
    Combined permission for land record access
    """
    
    def has_object_permission(self, request, view, obj):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Admin and vigilance have full access
        if request.user.user_type in ['ADMIN', 'VIGILANCE']:
            return True
        
        # Land owner access
        if hasattr(obj, 'owner') and obj.owner == request.user:
            return True
        
        # Nominee access
        if hasattr(obj, 'nominee_relationships'):
            return obj.nominee_relationships.filter(
                nominee=request.user, 
                is_active=True
            ).exists()
        
        # Government official jurisdiction access
        if request.user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            if hasattr(obj, 'get_jurisdiction_data'):
                jurisdiction_data = obj.get_jurisdiction_data()
                user_filter = request.user.get_jurisdiction_filter()
                
                for key, value in user_filter.items():
                    if jurisdiction_data.get(key) != value:
                        return False
                
                return True
        
        return False


class CanConsentMutation(permissions.BasePermission):
    """
    Permission to check if user can consent to mutations
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        return request.user.can_perform_action('consent_mutation')
    
    def has_object_permission(self, request, view, obj):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Land owner can consent to their own land mutations
        if hasattr(obj, 'owner') and obj.owner == request.user:
            return True
        
        # Nominee can consent if they have permission
        if hasattr(obj, 'nominee_relationships'):
            nominee_rel = obj.nominee_relationships.filter(
                nominee=request.user,
                is_active=True,
                can_consent_mutations=True
            ).first()
            return nominee_rel is not None
        
        return False
