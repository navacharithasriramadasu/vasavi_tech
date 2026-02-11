"""
Custom permissions for Land Registry app
"""

from rest_framework import permissions
from django.contrib.auth.models import AnonymousUser


class CanViewLandRecords(permissions.BasePermission):
    """
    Permission to view land records based on role and jurisdiction
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # All authenticated users can view some land records
        return request.user.is_authenticated and request.user.mobile_verified
    
    def has_object_permission(self, request, view, obj):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Admin and vigilance have full access
        if user.user_type in ['ADMIN', 'VIGILANCE']:
            return True
        
        # Land owner can view their own land
        if user.user_type == 'LAND_OWNER' and hasattr(obj, 'current_owner'):
            return obj.current_owner == user
        
        # Nominee can view nominated land
        if user.user_type == 'NOMINee' and hasattr(obj, 'current_owner'):
            return obj.current_owner.nomininee_relationships.filter(
                nominee=user,
                is_active=True,
                is_verified=True
            ).exists()
        
        # Government officials have jurisdiction-based access
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            if hasattr(obj, 'get_jurisdiction_data'):
                jurisdiction_data = obj.get_jurisdiction_data()
                user_filter = user.get_jurisdiction_filter()
                
                # Check if object's jurisdiction matches user's jurisdiction
                for key, value in user_filter.items():
                    if jurisdiction_data.get(key) != value:
                        return False
                
                return True
        
        return False


class CanCreateLandRecords(permissions.BasePermission):
    """
    Permission to create new land records
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Only government officials can create land records
        return request.user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']


class CanUpdateLandRecords(permissions.BasePermission):
    """
    Permission to update land records
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Government officials can update land records
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']:
            return True
        
        # Land owners can update limited fields
        if user.user_type == 'LAND_OWNER':
            return True
        
        return False
    
    def has_object_permission(self, request, view, obj):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Government officials have full update permissions within jurisdiction
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']:
            if hasattr(obj, 'get_jurisdiction_data'):
                jurisdiction_data = obj.get_jurisdiction_data()
                user_filter = user.get_jurisdiction_filter()
                
                for key, value in user_filter.items():
                    if jurisdiction_data.get(key) != value:
                        return False
                
                return True
            return True
        
        # Land owners can only update their own land
        if user.user_type == 'LAND_OWNER' and hasattr(obj, 'current_owner'):
            return obj.current_owner == user
        
        return False


class CanVerifyLandRecords(permissions.BasePermission):
    """
    Permission to verify land records
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Only government officials can verify land records
        return request.user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']


class CanBlockLandRecords(permissions.BasePermission):
    """
    Permission to block land records
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Only Tahsildar, RDO, and Admin can block land records
        return request.user.user_type in ['TAHSILDAR', 'RDO', 'ADMIN']


class CanViewOwnershipHistory(permissions.BasePermission):
    """
    Permission to view ownership history
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        return request.user.is_authenticated and request.user.mobile_verified
    
    def has_object_permission(self, request, view, obj):
        # Use the same logic as CanViewLandRecords
        return CanViewLandRecords().has_object_permission(request, view, obj.land_parcel)


class CanUploadDocuments(permissions.BasePermission):
    """
    Permission to upload land documents
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Government officials can upload documents
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']:
            return True
        
        # Land owners can upload documents for their own land
        if user.user_type == 'LAND_OWNER':
            return True
        
        return False
    
    def has_object_permission(self, request, view, obj):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Government officials can upload documents within jurisdiction
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']:
            if hasattr(obj, 'get_jurisdiction_data'):
                jurisdiction_data = obj.get_jurisdiction_data()
                user_filter = user.get_jurisdiction_filter()
                
                for key, value in user_filter.items():
                    if jurisdiction_data.get(key) != value:
                        return False
                
                return True
            return True
        
        # Land owners can upload documents for their own land
        if user.user_type == 'LAND_OWNER' and hasattr(obj, 'current_owner'):
            return obj.current_owner == user
        
        return False


class CanManageEncumbrances(permissions.BasePermission):
    """
    Permission to manage land encumbrances
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Only government officials can manage encumbrances
        return request.user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']


class CanManageTaxRecords(permissions.BasePermission):
    """
    Permission to manage tax records
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Only government officials can manage tax records
        return request.user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']


class HasJurisdictionAccess(permissions.BasePermission):
    """
    Check if user has jurisdiction-based access to land records
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Admin and vigilance have full access
        if request.user.user_type in ['ADMIN', 'VIGILANCE']:
            return True
        
        # All other authenticated users have some level of access
        return request.user.is_authenticated and request.user.mobile_verified
    
    def has_object_permission(self, request, view, obj):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Admin and vigilance have full access
        if user.user_type in ['ADMIN', 'VIGILANCE']:
            return True
        
        # Land owners can access their own records
        if user.user_type == 'LAND_OWNER' and hasattr(obj, 'current_owner'):
            return obj.current_owner == user
        
        # Nominees can access nominated records
        if user.user_type == 'NOMINEE' and hasattr(obj, 'current_owner'):
            return obj.current_owner.nomininee_relationships.filter(
                nominee=user,
                is_active=True,
                is_verified=True
            ).exists()
        
        # Government officials have jurisdiction-based access
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            if hasattr(obj, 'get_jurisdiction_data'):
                jurisdiction_data = obj.get_jurisdiction_data()
                user_filter = user.get_jurisdiction_filter()
                
                # Check if object's jurisdiction matches user's jurisdiction
                for key, value in user_filter.items():
                    if jurisdiction_data.get(key) != value:
                        return False
                
                return True
        
        return False


class IsOwnerOrNomineeOrOfficial(permissions.BasePermission):
    """
    Combined permission for land record access
    Includes owners, nominees, and government officials
    """
    
    def has_object_permission(self, request, view, obj):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Admin and vigilance have full access
        if user.user_type in ['ADMIN', 'VIGILANCE']:
            return True
        
        # Land owner access
        if hasattr(obj, 'current_owner') and obj.current_owner == user:
            return True
        
        # Nominee access
        if hasattr(obj, 'current_owner'):
            return obj.current_owner.nomininee_relationships.filter(
                nominee=user,
                is_active=True,
                is_verified=True
            ).exists()
        
        # Government official jurisdiction access
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            if hasattr(obj, 'get_jurisdiction_data'):
                jurisdiction_data = obj.get_jurisdiction_data()
                user_filter = user.get_jurisdiction_filter()
                
                for key, value in user_filter.items():
                    if jurisdiction_data.get(key) != value:
                        return False
                
                return True
        
        return False


class CanAccessFinancialData(permissions.BasePermission):
    """
    Permission to access financial data (market values, etc.)
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Government officials can access financial data
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN', 'VIGILANCE']:
            return True
        
        # Land owners can access their own financial data
        if user.user_type == 'LAND_OWNER':
            return True
        
        return False
    
    def has_object_permission(self, request, view, obj):
        if isinstance(request.user, AnonymousUser):
            return False
        
        user = request.user
        
        # Government officials have access within jurisdiction
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN', 'VIGILANCE']:
            if hasattr(obj, 'get_jurisdiction_data'):
                jurisdiction_data = obj.get_jurisdiction_data()
                user_filter = user.get_jurisdiction_filter()
                
                # Admin and vigilance have full access
                if user.user_type in ['ADMIN', 'VIGILANCE']:
                    return True
                
                for key, value in user_filter.items():
                    if jurisdiction_data.get(key) != value:
                        return False
                
                return True
            return True
        
        # Land owners can access their own financial data
        if user.user_type == 'LAND_OWNER' and hasattr(obj, 'current_owner'):
            return obj.current_owner == user
        
        return False


class CanInitiateMutation(permissions.BasePermission):
    """
    Permission to initiate land mutation
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Only VRO and above can initiate mutations
        return request.user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']


class CanApproveMutation(permissions.BasePermission):
    """
    Permission to approve land mutation
    """
    
    def has_permission(self, request, view):
        if isinstance(request.user, AnonymousUser):
            return False
        
        # Only Tahsildar and above can approve mutations
        return request.user.user_type in ['TAHSILDAR', 'RDO', 'ADMIN']
