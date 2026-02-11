"""
ILRS Role-Based Permissions
Implements strict role-based access control for all workflows
"""

from rest_framework import permissions


class IsVRO(permissions.BasePermission):
    """Check if user is Village Revenue Officer"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type == 'VRO'
        )


class IsTahsildar(permissions.BasePermission):
    """Check if user is Tahsildar"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type == 'TAHSILDAR'
        )


class IsRDO(permissions.BasePermission):
    """Check if user is Revenue Divisional Officer"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type == 'RDO'
        )


class IsVigilance(permissions.BasePermission):
    """Check if user is Vigilance Officer"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type == 'VIGILANCE'
        )


class IsLandOwner(permissions.BasePermission):
    """Check if user is Land Owner"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type == 'LAND_OWNER'
        )


class IsNominee(permissions.BasePermission):
    """Check if user is Nominee"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type == 'NOMINEE'
        )


class CanInitiateDigitization(permissions.BasePermission):
    """Can initiate land record digitization"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type == 'VRO' and
            request.user.can_perform_action('initiate_digitization')
        )


class CanVerifyDigitization(permissions.BasePermission):
    """Can verify digitization requests"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type == 'TAHSILDAR' and
            request.user.can_perform_action('verify_digitization')
        )


class CanInitiateMutation(permissions.BasePermission):
    """Can initiate mutation requests"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type == 'VRO' and
            request.user.can_perform_action('initiate_mutation')
        )


class CanReviewMutation(permissions.BasePermission):
    """Can review mutation requests"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type in ['TAHSILDAR', 'RDO'] and
            request.user.can_perform_action('review_mutation')
        )


class CanApproveMutation(permissions.BasePermission):
    """Can approve mutation requests"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type in ['TAHSILDAR', 'RDO'] and
            request.user.can_perform_action('approve_mutation')
        )


class CanInitiateBlocking(permissions.BasePermission):
    """Can initiate record blocking"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type in ['VRO', 'TAHSILDAR'] and
            request.user.can_perform_action('initiate_blocking')
        )


class CanApproveBlocking(permissions.BasePermission):
    """Can approve blocking requests"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type in ['TAHSILDAR', 'RDO'] and
            request.user.can_perform_action('approve_blocking')
        )


class CanViewOwnLand(permissions.BasePermission):
    """Can view own land records only"""
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Land owners can only view their own land
        if request.user.user_type == 'LAND_OWNER':
            if hasattr(obj, 'current_owner'):
                return obj.current_owner == request.user
            elif hasattr(obj, 'land_parcel'):
                return obj.land_parcel.current_owner == request.user
        
        return False


class CanViewJurisdictionLand(permissions.BasePermission):
    """Can view land records within jurisdiction"""
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        return request.user.user_type in ['VRO', 'TAHSILDAR', 'RDO']
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Get jurisdiction filter for user
        jurisdiction_filter = request.user.get_jurisdiction_filter()
        
        # Apply jurisdiction filter to land parcel
        if hasattr(obj, 'land_parcel'):
            land_parcel = obj.land_parcel
        elif hasattr(obj, 'current_owner'):
            land_parcel = obj
        else:
            return True  # Not a land-related object
        
        # Check if land parcel is within user's jurisdiction
        if jurisdiction_filter:
            village = land_parcel.survey_number.village
            
            if 'village_code' in jurisdiction_filter:
                return village.code == jurisdiction_filter['village_code']
            elif 'taluk_code' in jurisdiction_filter:
                return village.taluk.code == jurisdiction_filter['taluk_code']
            elif 'revenue_division_code' in jurisdiction_filter:
                return village.taluk.revenue_division.code == jurisdiction_filter['revenue_division_code']
        
        return True


class CanProvideConsent(permissions.BasePermission):
    """Can provide consent for requests"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type in ['LAND_OWNER', 'NOMINEE'] and
            request.user.can_perform_action('consent_mutation')
        )
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Check if user is the owner or nominee for this request
        if hasattr(obj, 'current_owner'):
            if obj.current_owner == request.user:
                return True
        
        if hasattr(obj, 'land_parcel'):
            if obj.land_parcel.current_owner == request.user:
                return True
        
        # Check nominee relationships
        from apps.authentication.models import NomineeRelationship
        if hasattr(obj, 'current_owner'):
            nominee_rel = NomineeRelationship.objects.filter(
                nominee=request.user,
                land_owner=obj.current_owner,
                is_active=True,
                is_verified=True,
                can_consent_mutations=True
            ).exists()
            if nominee_rel:
                return True
        
        if hasattr(obj, 'land_parcel'):
            nominee_rel = NomineeRelationship.objects.filter(
                nominee=request.user,
                land_owner=obj.land_parcel.current_owner,
                is_active=True,
                is_verified=True,
                can_consent_mutations=True
            ).exists()
            if nominee_rel:
                return True
        
        return False


class CanViewAuditLogs(permissions.BasePermission):
    """Can view audit logs (Vigilance only)"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type == 'VIGILANCE' and
            request.user.can_perform_action('view_all_audit_logs')
        )


class CanAccessSensitiveData(permissions.BasePermission):
    """Can access sensitive data"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type in ['VIGILANCE', 'ADMIN'] and
            request.user.can_perform_action('access_sensitive_data')
        )


class IsOwnerOrNominee(permissions.BasePermission):
    """Check if user is owner or nominee of the land"""
    
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False
        
        # Check if user is the owner
        if hasattr(obj, 'current_owner') and obj.current_owner == request.user:
            return True
        
        if hasattr(obj, 'land_parcel') and obj.land_parcel.current_owner == request.user:
            return True
        
        # Check if user is a nominee
        from apps.authentication.models import NomineeRelationship
        
        land_owner = None
        if hasattr(obj, 'current_owner'):
            land_owner = obj.current_owner
        elif hasattr(obj, 'land_parcel'):
            land_owner = obj.land_parcel.current_owner
        
        if land_owner:
            nominee_rel = NomineeRelationship.objects.filter(
                nominee=request.user,
                land_owner=land_owner,
                is_active=True,
                is_verified=True
            ).exists()
            if nominee_rel:
                return True
        
        return False


class CanManageUsers(permissions.BasePermission):
    """Can manage users (Admin only)"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type == 'ADMIN' and
            request.user.can_perform_action('user_management')
        )


class CanViewSystemStatus(permissions.BasePermission):
    """Can view system status"""
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and 
            request.user.user_type in ['ADMIN', 'VIGILANCE'] and
            request.user.can_perform_action('view_all_data')
        )


class IsAuthorizedForRequest(permissions.BasePermission):
    """Check if user is authorized for specific request type"""
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        request_type = getattr(view, 'request_type', None)
        
        if request_type == 'MUTATION':
            return request.user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'LAND_OWNER', 'NOMINEE']
        elif request_type == 'BLOCKING':
            return request.user.user_type in ['VRO', 'TAHSILDAR', 'RDO', 'LAND_OWNER', 'NOMINEE']
        elif request_type == 'SALE':
            return request.user.user_type in ['VRO', 'TAHSILDAR', 'LAND_OWNER']
        elif request_type == 'INHERITANCE':
            return request.user.user_type in ['VRO', 'TAHSILDAR', 'LAND_OWNER']
        elif request_type == 'DIGITIZATION':
            return request.user.user_type in ['VRO', 'TAHSILDAR']
        
        return False


class HasValidJurisdiction(permissions.BasePermission):
    """Check if user has valid jurisdiction for the action"""
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Admin and Vigilance have full access
        if request.user.user_type in ['ADMIN', 'VIGILANCE']:
            return True
        
        # Check if user has jurisdiction code
        if not request.user.jurisdiction_code:
            return False
        
        return True
