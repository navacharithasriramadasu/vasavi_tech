"""
Land Registry Views for ILRS
Handles land parcel management, ULPID operations, and jurisdiction-based access
"""

import uuid
from decimal import Decimal
from django.shortcuts import get_object_or_404
from django.db import transaction
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    LandParcel, LandOwnershipHistory, LandTaxRecord, SurveyNumber
)
from .serializers import (
    LandParcelSerializer, LandParcelDetailSerializer,
    LandOwnershipHistorySerializer, LandTaxRecordSerializer,
    SurveyNumberSerializer
)
from .permissions import (
    HasJurisdictionAccess, IsOwnerOrNomineeOrOfficial,
    CanViewLandRecords, CanCreateLandRecords
)
from .utils import generate_ulpid, calculate_land_value


class LandParcelListCreateView(generics.ListCreateAPIView):
    """
    List and create land parcels with jurisdiction-based filtering
    """
    serializer_class = LandParcelSerializer
    permission_classes = [permissions.IsAuthenticated, HasJurisdictionAccess]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'current_owner', 'ownership_type', 'land_classification',
        'is_active', 'is_blocked', 'verification_level'
    ]
    search_fields = ['ulpid', 'survey_number__survey_number']
    ordering_fields = ['created_at', 'updated_at', 'ulpid']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """
        Filter queryset based on user jurisdiction and role
        """
        user = self.request.user
        queryset = LandParcel.objects.select_related(
            'current_owner', 'survey_number__village__taluk__revenue_division__district__state'
        ).prefetch_related('documents', 'encumbrances')
        
        # Admin and vigilance see all
        if user.user_type in ['ADMIN', 'VIGILANCE']:
            return queryset
        
        # Land owners see only their land
        if user.user_type == 'LAND_OWNER':
            return queryset.filter(current_owner=user)
        
        # Nominees see nominated land
        if user.user_type == 'NOMINEE':
            # Get land parcels where user is an active nominee
            nominated_owners = user.nominations.filter(
                is_active=True,
                is_verified=True
            ).values_list('land_owner', flat=True)
            return queryset.filter(current_owner__in=nominated_owners)
        
        # Government officials see jurisdiction-based data
        jurisdiction_filter = user.get_jurisdiction_filter()
        if jurisdiction_filter:
            # Apply jurisdiction filter through survey number relationships
            if 'village_code' in jurisdiction_filter:
                queryset = queryset.filter(
                    survey_number__village__code=jurisdiction_filter['village_code']
                )
            elif 'taluk_code' in jurisdiction_filter:
                queryset = queryset.filter(
                    survey_number__village__taluk__code=jurisdiction_filter['taluk_code']
                )
            elif 'revenue_division_code' in jurisdiction_filter:
                queryset = queryset.filter(
                    survey_number__village__taluk__revenue_division__code=jurisdiction_filter['revenue_division_code']
                )
            elif 'district_code' in jurisdiction_filter:
                queryset = queryset.filter(
                    survey_number__village__taluk__revenue_division__district__code=jurisdiction_filter['district_code']
                )
        
        return queryset
    
    def perform_create(self, serializer):
        """
        Create land parcel with proper authorization and validation
        """
        user = self.request.user
        
        # Only government officials can create land records
        if not user.can_perform_action('create_land_records'):
            raise permissions.PermissionDenied("You don't have permission to create land records")
        
        # Generate ULPID if not provided
        ulpid = serializer.validated_data.get('ulpid')
        if not ulpid:
            survey_number = serializer.validated_data['survey_number']
            parcel_number = serializer.validated_data['parcel_number']
            ulpid = generate_ulpid(survey_number, parcel_number)
            serializer.validated_data['ulpid'] = ulpid
        
        # Set created by and save
        serializer.save()
        
        # Log creation for audit
        from apps.audit.utils import log_land_action
        log_land_action(
            user=user,
            action='LAND_PARCEL_CREATED',
            land_parcel=serializer.instance,
            details={'ulpid': ulpid}
        )


class LandParcelDetailView(generics.RetrieveUpdateAPIView):
    """
    Retrieve, update land parcel details
    """
    serializer_class = LandParcelDetailSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrNomineeOrOfficial]
    
    def get_queryset(self):
        return LandParcel.objects.select_related(
            'current_owner', 'survey_number__village__taluk__revenue_division__district__state'
        ).prefetch_related('documents', 'encumbrances', 'ownership_history')
    
    def get_object(self):
        ulpid = self.kwargs.get('ulpid')
        return get_object_or_404(LandParcel, ulpid=ulpid)
    
    def update(self, request, *args, **kwargs):
        """
        Update land parcel with proper authorization
        """
        user = request.user
        land_parcel = self.get_object()
        
        # Check update permissions
        if user.user_type == 'LAND_OWNER':
            # Land owners can only update limited fields
            allowed_fields = ['ownership_type', 'ownership_percentage']
            data = {k: v for k, v in request.data.items() if k in allowed_fields}
            request._full_data = data
        
        elif user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            # Officials can update verification status and other fields
            if not user.can_perform_action('update_land_records'):
                raise permissions.PermissionDenied("You don't have permission to update land records")
        
        return super().update(request, *args, **kwargs)


class LandParcelSearchView(APIView):
    """
    Search land parcels by various criteria
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        """
        Search land parcels with advanced filtering
        """
        query_params = request.query_params
        user = request.user
        
        queryset = LandParcel.objects.select_related(
            'current_owner', 'survey_number__village__taluk__revenue_division__district__state'
        )
        
        # Apply jurisdiction-based filtering
        if user.user_type not in ['ADMIN', 'VIGILANCE']:
            jurisdiction_filter = user.get_jurisdiction_filter()
            if jurisdiction_filter:
                if 'village_code' in jurisdiction_filter:
                    queryset = queryset.filter(
                        survey_number__village__code=jurisdiction_filter['village_code']
                    )
        
        # Search by ULPID
        ulpid = query_params.get('ulpid')
        if ulpid:
            queryset = queryset.filter(ulpid__icontains=ulpid)
        
        # Search by survey number
        survey_number = query_params.get('survey_number')
        if survey_number:
            queryset = queryset.filter(survey_number__survey_number__icontains=survey_number)
        
        # Search by owner name
        owner_name = query_params.get('owner_name')
        if owner_name:
            queryset = queryset.filter(
                current_owner__first_name__icontains=owner_name
            ) | queryset.filter(
                current_owner__last_name__icontains=owner_name
            )
        
        # Search by owner mobile
        owner_mobile = query_params.get('owner_mobile')
        if owner_mobile:
            queryset = queryset.filter(current_owner__mobile_number__icontains=owner_mobile)
        
        # Filter by village
        village_code = query_params.get('village_code')
        if village_code:
            queryset = queryset.filter(survey_number__village__code=village_code)
        
        # Filter by land classification
        land_classification = query_params.get('land_classification')
        if land_classification:
            queryset = queryset.filter(
                survey_number__land_classification=land_classification
            )
        
        # Filter by area range
        area_min = query_params.get('area_min')
        area_max = query_params.get('area_max')
        if area_min:
            queryset = queryset.filter(area__gte=Decimal(area_min))
        if area_max:
            queryset = queryset.filter(area__lte=Decimal(area_max))
        
        # Pagination
        page_size = int(query_params.get('page_size', 20))
        page = int(query_params.get('page', 1))
        start = (page - 1) * page_size
        end = start + page_size
        
        total_count = queryset.count()
        land_parcels = queryset[start:end]
        
        serializer = LandParcelSerializer(land_parcels, many=True)
        
        return Response({
            'count': total_count,
            'page': page,
            'page_size': page_size,
            'results': serializer.data
        })


class LandOwnershipHistoryView(generics.ListAPIView):
    """
    View ownership history for a land parcel
    """
    serializer_class = LandOwnershipHistorySerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrNomineeOrOfficial]
    
    def get_queryset(self):
        ulpid = self.kwargs.get('ulpid')
        land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
        return LandOwnershipHistory.objects.filter(
            land_parcel=land_parcel
        ).select_related('previous_owner', 'new_owner', 'initiated_by', 'approved_by').order_by('-created_at')


# Temporarily comment out LandDocumentListCreateView as LandDocument model doesn't exist
# class LandDocumentListCreateView(generics.ListCreateAPIView):
#     """
#     List and create documents for land parcels
#     """
#     serializer_class = LandDocumentSerializer
#     permission_classes = [permissions.IsAuthenticated, IsOwnerOrNomineeOrOfficial]
#     
#     def get_queryset(self):
#         ulpid = self.kwargs.get('ulpid')
#         land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
#         return LandDocument.objects.filter(
#             land_parcel=land_parcel
#         ).select_related('uploaded_by', 'verified_by').order_by('-uploaded_at')
#     
#     def perform_create(self, serializer):
#         """
#         Create document with proper authorization
#         """
#         user = self.request.user
#         ulpid = self.kwargs.get('ulpid')
#         land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
#         
#         # Check permissions
#         if user.user_type == 'LAND_OWNER':
#             if land_parcel.current_owner != user:
#                 raise permissions.PermissionDenied("You can only upload documents for your own land")
#         elif user.user_type not in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']:
#             raise permissions.PermissionDenied("You don't have permission to upload documents")
#         
#         serializer.save(
#             land_parcel=land_parcel,
#             uploaded_by=user
#         )


# Temporarily comment out LandEncumbranceListCreateView as LandEncumbrance model doesn't exist
# class LandEncumbranceListCreateView(generics.ListCreateAPIView):
#     """
#     List and create encumbrances for land parcels
#     """
#     serializer_class = LandEncumbranceSerializer
#     permission_classes = [permissions.IsAuthenticated, IsOwnerOrNomineeOrOfficial]
#     
#     def get_queryset(self):
#         ulpid = self.kwargs.get('ulpid')
#         land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
#         return LandEncumbrance.objects.filter(
#             land_parcel=land_parcel
#         ).select_related('created_by').order_by('-created_at')
#     
#     def perform_create(self, serializer):
#         """
#         Create encumbrance with proper authorization
#         """
#         user = self.request.user
#         ulpid = self.kwargs.get('ulpid')
#         land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
#         
#         # Only officials can create encumbrances
#         if user.user_type not in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']:
#             raise permissions.PermissionDenied("You don't have permission to create encumbrances")
#         
#         serializer.save(
#             land_parcel=land_parcel,
#             created_by=user
#         )


class LandTaxRecordListCreateView(generics.ListCreateAPIView):
    """
    List and create tax records for land parcels
    """
    serializer_class = LandTaxRecordSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrNomineeOrOfficial]
    
    def get_queryset(self):
        ulpid = self.kwargs.get('ulpid')
        land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
        return LandTaxRecord.objects.filter(
            land_parcel=land_parcel
        ).select_related('recorded_by').order_by('-tax_year')
    
    def perform_create(self, serializer):
        """
        Create tax record with proper authorization
        """
        user = self.request.user
        ulpid = self.kwargs.get('ulpid')
        land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
        
        # Only officials can create tax records
        if user.user_type not in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']:
            raise permissions.PermissionDenied("You don't have permission to create tax records")
        
        serializer.save(
            land_parcel=land_parcel,
            recorded_by=user
        )


class SurveyNumberListView(generics.ListAPIView):
    """
    List survey numbers for a village
    """
    serializer_class = SurveyNumberSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        village_code = self.kwargs.get('village_code')
        return SurveyNumber.objects.filter(
            village__code=village_code
        ).select_related('village__taluk__revenue_division__district__state').order_by('survey_number')


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def land_parcel_summary(request, ulpid):
    """
    Get summary information for a land parcel
    """
    land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
    
    # Check access permissions
    if not HasJurisdictionAccess().has_object_permission(request, None, land_parcel):
        return Response(
            {'error': 'Access denied'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Get summary data
    summary = {
        'ulpid': land_parcel.ulpid,
        'area': land_parcel.area,
        'ownership_type': land_parcel.ownership_type,
        'current_owner': {
            'name': land_parcel.current_owner.get_full_name(),
            'mobile': land_parcel.current_owner.mobile_number,
        },
        'location': {
            'survey_number': land_parcel.survey_number.survey_number,
            'village': land_parcel.survey_number.village.name,
            'taluk': land_parcel.survey_number.village.taluk.name,
            'district': land_parcel.survey_number.village.taluk.revenue_division.district.name,
            'state': land_parcel.survey_number.village.taluk.revenue_division.district.state.name,
        },
        'status': {
            'is_active': land_parcel.is_active,
            'is_blocked': land_parcel.is_blocked,
            'is_disputed': land_parcel.is_disputed,
            'verification_level': land_parcel.verification_level,
        },
        'counts': {
            'documents': land_parcel.documents.count(),
            'encumbrances': land_parcel.encumbrances.filter(is_active=True).count(),
            'ownership_changes': land_parcel.ownership_history.count(),
        }
    }
    
    return Response(summary)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def verify_land_parcel(request, ulpid):
    """
    Verify a land parcel (for government officials)
    """
    user = request.user
    
    # Only officials can verify land parcels
    if user.user_type not in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']:
        return Response(
            {'error': 'Only government officials can verify land parcels'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
    
    # Check jurisdiction
    jurisdiction_filter = user.get_jurisdiction_filter()
    if jurisdiction_filter:
        land_jurisdiction = land_parcel.get_jurisdiction_data()
        for key, value in jurisdiction_filter.items():
            if land_jurisdiction.get(key) != value:
                return Response(
                    {'error': 'Land parcel is outside your jurisdiction'},
                    status=status.HTTP_403_FORBIDDEN
                )
    
    verification_level = request.data.get('verification_level')
    verification_notes = request.data.get('notes', '')
    
    # Update verification status
    if user.user_type == 'VRO':
        land_parcel.verification_level = 'VRO_VERIFIED'
    elif user.user_type == 'TAHSILDAR':
        land_parcel.verification_level = 'TAHSILDAR_VERIFIED'
    elif user.user_type == 'RDO':
        land_parcel.verification_level = 'RDO_VERIFIED'
    elif user.user_type == 'ADMIN':
        land_parcel.verification_level = 'FINAL_VERIFIED'
        land_parcel.is_verified = True
    
    land_parcel.save()
    
    # Log verification
    from apps.audit.utils import log_land_action
    log_land_action(
        user=user,
        action='LAND_PARCEL_VERIFIED',
        land_parcel=land_parcel,
        details={
            'verification_level': land_parcel.verification_level,
            'notes': verification_notes
        }
    )
    
    return Response({
        'message': 'Land parcel verified successfully',
        'verification_level': land_parcel.verification_level,
        'is_verified': land_parcel.is_verified
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def my_land_parcels(request):
    """
    Get land parcels for the current user (land owners and nominees)
    """
    user = request.user
    
    if user.user_type not in ['LAND_OWNER', 'NOMINEE']:
        return Response(
            {'error': 'This endpoint is only for land owners and nominees'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    if user.user_type == 'LAND_OWNER':
        land_parcels = LandParcel.objects.filter(
            current_owner=user,
            is_active=True
        ).select_related('survey_number__village__taluk__revenue_division__district__state')
    else:  # NOMINEE
        nominated_owners = user.nominations.filter(
            is_active=True,
            is_verified=True
        ).values_list('land_owner', flat=True)
        land_parcels = LandParcel.objects.filter(
            current_owner__in=nominated_owners,
            is_active=True
        ).select_related('current_owner', 'survey_number__village__taluk__revenue_division__district__state')
    
    serializer = LandParcelSerializer(land_parcels, many=True)
    return Response(serializer.data)
