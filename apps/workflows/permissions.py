"""
Custom permissions for Workflow app
"""

from rest_framework import permissions
from django.contrib.auth.models import AnonymousUser


class CanInitiateDigitization(permissions.BasePermission):
    """
    Permission to initiate assisted digitization
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Only VRO and above can initiate digitization
        return request.user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']


class CanVerifyDigitization(permissions.BasePermission):
    """
    Permission to verify digitization requests
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Only VRO and above can verify digitization
        return request.user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']


class CanInitiateMutation(permissions.BasePermission):
    """
    Permission to initiate land mutation
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Only VRO and above can initiate mutations
        return request.user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']


class CanReviewMutation(permissions.BasePermission):
    """
    Permission to review mutation requests
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Only VRO and above can review mutations
        return request.user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']


class CanApproveMutation(permissions.BasePermission):
    """
    Permission to approve mutation requests
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Only Tahsildar and above can approve mutations
        return request.user.user_type in ['TAHSILDAR', 'RDO', 'ADMIN']


class CanInitiateBlocking(permissions.BasePermission):
    """
    Permission to initiate record blocking
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Only Tahsildar and above can initiate blocking
        return request.user.user_type in ['TAHSILDAR', 'RDO', 'ADMIN']


class CanApproveBlocking(permissions.BasePermission):
    """
    Permission to approve record blocking
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Only Tahsildar and above can approve blocking
        return request.user.user_type in ['TAHSILDAR', 'RDO', 'ADMIN']


class CanSubmitConsent(permissions.BasePermission):
    """
    Permission to submit consent for mutations
    """
    
    def has_object_permission(self, request, view, obj):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Owner can submit consent
        if hasattr(obj, 'current_owner') and obj.current_owner == user:
            return True
        
        # Active nominees can submit consent
        if hasattr(obj, 'land_parcel'):
            return obj.land_parcel.get_active_nominees().filter(nominee=user).exists()
        
        return False


class CanContestBlocking(permissions.BasePermission):
    """
    Permission to contest record blocking
    """
    
    def has_object_permission(self, request, view, obj):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Check if blocking can be contested
        if not obj.can_be_contested():
            return False
        
        # Owner can contest
        if hasattr(obj, 'land_parcel') and obj.land_parcel.current_owner == user:
            return True
        
        # Active nominees can contest
        if hasattr(obj, 'land_parcel'):
            return obj.land_parcel.get_active_nominees().filter(nominee=user).exists()
        
        return False


class HasWorkflowJurisdiction(permissions.BasePermission):
    """
    Check if user has jurisdiction-based access to workflows
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Admin and vigilance have full access
        if user.user_type in ['ADMIN', 'VIGILANCE']:
            return True
        
        # Government officials have jurisdiction-based access
        return user.user_type in ['VRO', 'TAHSILDAR', 'RDO']
    
    def has_object_permission(self, request, view, obj):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Admin and vigilance have full access
        if user.user_type in ['ADMIN', 'VIGILANCE']:
            return True
        
        # Check jurisdiction for government officials
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            if hasattr(obj, 'land_parcel'):
                jurisdiction_data = obj.land_parcel.get_jurisdiction_data()
                user_filter = user.get_jurisdiction_filter()
                
                for key, value in user_filter.items():
                    if jurisdiction_data.get(key) != value:
                        return False
                
                return True
        
        # Land owners and nominees can access their own workflows
        if user.user_type in ['LAND_OWNER', 'NOMINEE']:
            if hasattr(obj, 'current_owner') and obj.current_owner == user:
                return True
            
            if hasattr(obj, 'land_parcel'):
                return obj.land_parcel.get_active_nominees().filter(nominee=user).exists()
        
        return False


class CanManageWorkflowTemplates(permissions.BasePermission):
    """
    Permission to manage workflow templates
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Only Admin can manage workflow templates
        return request.user.user_type == 'ADMIN'


class CanViewWorkflowStatistics(permissions.BasePermission):
    """
    Permission to view workflow statistics
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Government officials can view statistics
        return user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN', 'VIGILANCE']


class IsWorkflowOwnerOrOfficial(permissions.BasePermission):
    """
    Combined permission for workflow access
    Includes workflow owners and government officials
    """
    
    def has_object_permission(self, request, view, obj):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Admin and vigilance have full access
        if user.user_type in ['ADMIN', 'VIGILANCE']:
            return True
        
        # Government officials have jurisdiction-based access
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            if hasattr(obj, 'land_parcel'):
                jurisdiction_data = obj.land_parcel.get_jurisdiction_data()
                user_filter = user.get_jurisdiction_filter()
                
                for key, value in user_filter.items():
                    if jurisdiction_data.get(key) != value:
                        return False
                
                return True
        
        # Workflow owners can access their own workflows
        if hasattr(obj, 'requested_by') and obj.requested_by == user:
            return True
        
        if hasattr(obj, 'initiated_by') and obj.initiated_by == user:
            return True
        
        # Land owners can access workflows related to their land
        if hasattr(obj, 'land_parcel') and obj.land_parcel.current_owner == user:
            return True
        
        # Nominees can access workflows related to nominated land
        if hasattr(obj, 'land_parcel'):
            return obj.land_parcel.get_active_nominees().filter(nominee=user).exists()
        
        return False


class CanAccessFinancialWorkflowData(permissions.BasePermission):
    """
    Permission to access financial data in workflows
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Government officials can access financial data
        return user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN', 'VIGILANCE']
    
    def has_object_permission(self, request, view, obj):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Government officials have access within jurisdiction
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN', 'VIGILANCE']:
            if hasattr(obj, 'land_parcel'):
                jurisdiction_data = obj.land_parcel.get_jurisdiction_data()
                user_filter = user.get_jurisdiction_filter()
                
                # Admin and vigilance have full access
                if user.user_type in ['ADMIN', 'VIGILANCE']:
                    return True
                
                for key, value in user_filter.items():
                    if jurisdiction_data.get(key) != value:
                        return False
                
                return True
            return True
        
        return False


class CanEscalateWorkflow(permissions.BasePermission):
    """
    Permission to escalate workflows
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Only officials who can review can also escalate
        return request.user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']
