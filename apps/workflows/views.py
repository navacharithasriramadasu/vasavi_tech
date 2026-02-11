"""
Workflow Views for ILRS
Handles digitization, mutation, blocking, sale/inheritance with dual consent and global alerts
"""

import uuid
import logging
from datetime import datetime, timedelta
from decimal import Decimal
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db import transaction
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView

logger = logging.getLogger(__name__)

from .models import (
    DigitizationRequest, MutationRequest, BlockingRequest, 
    SaleInheritanceRequest, ConsentResponse,
    AssistedDigitizationRequest
)
from .serializers import (
    AssistedDigitizationRequestSerializer, MutationRequestSerializer,
    BlockingRequestSerializer, SaleInheritanceRequestSerializer,
    ConsentResponseSerializer
)
from .permissions import (
    CanInitiateDigitization, CanVerifyDigitization,
    CanInitiateMutation, CanReviewMutation, CanApproveMutation,
    CanInitiateBlocking, CanApproveBlocking
)
from apps.land_registry.models import LandParcel
from apps.alerts.services import AlertService as GlobalAlertService
from apps.alerts.otp_service import OTPService
from apps.authentication.models import User

# Import comprehensive views with SMS
from .views_comprehensive import (
    api_digitization_request,
    api_mutation_request,
    api_sale_request,
    api_inheritance_request,
    api_document_upload,
    api_land_details,
    api_ai_risk_analysis,
    api_consent_status,
    api_otp_verification,
    vro_dashboard_comprehensive,
)


# VRO Workflow Views - Real Implementation
@login_required
def vro_digitization_new(request):
    """VRO initiates new land digitization"""
    if request.user.user_type != 'VRO':
        return redirect('login')
    
    if request.method == 'POST':
        try:
            # Generate ULPID
            ulpid = f"TS-2025-001-{DigitizationRequest.objects.count() + 1:03d}"
            
            # Create digitization request
            digitization = DigitizationRequest.objects.create(
                ulpid=ulpid,
                survey_number=request.POST.get('survey_number'),
                village=request.POST.get('village'),
                mandal=request.POST.get('mandal'),
                district=request.POST.get('district'),
                owner_name=request.POST.get('owner_name'),
                owner_mobile=request.POST.get('owner_mobile'),
                nominee_mobile=request.POST.get('nominee_mobile'),
                initiated_by=request.user,
                status='IN_PROGRESS'
            )
            
            # Handle document uploads
            if 'title_deed' in request.FILES:
                digitization.title_deed = request.FILES['title_deed']
            if 'survey_map' in request.FILES:
                digitization.survey_map = request.FILES['survey_map']
            if 'ownership_proof' in request.FILES:
                digitization.ownership_proof = request.FILES['ownership_proof']
            
            digitization.save()
            
            # Send alerts to owner and nominee
            GlobalAlertService.send_digitization_alert(digitization, request.user)
            
            messages.success(request, f'Digitization request {ulpid} created successfully!')
            return redirect('vro_dashboard')
            
        except Exception as e:
            messages.error(request, f'Error creating digitization request: {str(e)}')
    
    return render(request, 'workflows/vro_digitization_new.html')


@login_required
def vro_mutation_new(request):
    """VRO initiates new mutation request with mandatory dual consent"""
    if request.user.user_type != 'VRO':
        return redirect('login')
    
    if request.method == 'POST':
        try:
            land_parcel_id = request.POST.get('land_parcel')
            land_parcel = get_object_or_404(LandParcel, id=land_parcel_id)
            
            # Create mutation request
            mutation = MutationRequest.objects.create(
                land_parcel=land_parcel,
                mutation_reason=request.POST.get('mutation_reason'),
                initiated_by=request.user,
                status='PENDING_CONSENT'
            )
            
            # Handle document uploads
            if 'sale_deed' in request.FILES:
                mutation.sale_deed = request.FILES['sale_deed']
            if 'inheritance_certificate' in request.FILES:
                mutation.inheritance_certificate = request.FILES['inheritance_certificate']
            if 'court_order' in request.FILES:
                mutation.court_order = request.FILES['court_order']
            if 'other_documents' in request.FILES:
                mutation.other_documents = request.FILES['other_documents']
            
            mutation.save()
            
            # CRITICAL: Send alerts to BOTH owner and nominee with OTP
            owner_mobile = land_parcel.owner.mobile_number if land_parcel.owner else None
            nominee_mobile = land_parcel.nominee.mobile_number if land_parcel.nominee else None
            
            if owner_mobile:
                OTPService.send_consent_request(
                    owner_mobile, 
                    str(mutation.id), 
                    'mutation',
                    f"Land {land_parcel.ulpid} mutation initiated by {request.user.get_full_name()}"
                )
            
            if nominee_mobile:
                OTPService.send_consent_request(
                    nominee_mobile, 
                    str(mutation.id), 
                    'mutation',
                    f"Land {land_parcel.ulpid} mutation initiated by {request.user.get_full_name()}"
                )
            
            # Also send general alert
            GlobalAlertService.send_mutation_alert(land_parcel, request.user, str(mutation.id))
            
            messages.success(request, f'Mutation request {mutation.id} initiated! Consent required from owner and nominee.')
            return redirect('vro_dashboard')
            
        except Exception as e:
            messages.error(request, f'Error creating mutation request: {str(e)}')
    
    # Get land parcels for selection
    land_parcels = LandParcel.objects.all()
    return render(request, 'workflows/vro_mutation_new.html', {
        'land_parcels': land_parcels
    })


@login_required
def vro_blocking_new(request):
    """VRO initiates record blocking request - anti-silent abuse feature"""
    if request.user.user_type != 'VRO':
        return redirect('login')
    
    if request.method == 'POST':
        try:
            land_parcel_id = request.POST.get('land_parcel')
            land_parcel = get_object_or_404(LandParcel, id=land_parcel_id)
            
            # Create blocking request
            blocking = BlockingRequest.objects.create(
                land_parcel=land_parcel,
                blocking_reason=request.POST.get('blocking_reason'),
                written_justification=request.POST.get('written_justification'),
                legal_reference_number=request.POST.get('legal_reference_number'),
                initiated_by=request.user,
                status='PROPOSED'
            )
            
            # Handle document uploads
            if 'court_order' in request.FILES:
                blocking.court_order = request.FILES['court_order']
            if 'dispute_documentation' in request.FILES:
                blocking.dispute_documentation = request.FILES['dispute_documentation']
            
            blocking.save()
            
            # CRITICAL: Send alerts to Owner, Nominee, AND Tahsildar
            GlobalAlertService.send_blocking_alert(land_parcel, request.user, request.POST.get('blocking_reason'))
            
            # Create workflow notification for tracking
            try:
                from .services import WorkflowService
                WorkflowService.notify_blocking_initiated(blocking, request.user)
            except Exception as workflow_error:
                logger.error(f"Workflow notification error: {str(workflow_error)}")
            
            messages.success(request, f'Blocking request {blocking.id} proposed! Owner, nominee, and Tahsildar notified.')
            return redirect('vro_dashboard')
            
        except Exception as e:
            messages.error(request, f'Error creating blocking request: {str(e)}')
    
    # Get land parcels for selection
    land_parcels = LandParcel.objects.all()
    return render(request, 'workflows/vro_blocking_new.html', {
        'land_parcels': land_parcels
    })


@login_required
def vro_jurisdiction_lands(request):
    """VRO views jurisdiction land parcels - MANDATORY ALERTS"""
    if request.user.user_type != 'VRO':
        return redirect('login')
    
    land_parcels = LandParcel.objects.all()
    
    # CRITICAL: Send access alert for EACH land parcel viewed
    for parcel in land_parcels:
        GlobalAlertService.send_land_access_alert(parcel, request.user, "accessed via jurisdiction view")
    
    return render(request, 'workflows/vro_jurisdiction_lands.html', {
        'land_parcels': land_parcels
    })


@login_required
def vro_land_detail(request, ulpid):
    """VRO views specific land details - MANDATORY ALERT"""
    if request.user.user_type != 'VRO':
        return redirect('login')
    
    land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
    
    # CRITICAL: Send access alert for this specific land record
    GlobalAlertService.send_land_access_alert(land_parcel, request.user, "details viewed")
    
    return render(request, 'workflows/vro_land_detail.html', {
        'land_parcel': land_parcel
    })


# API Endpoints for VRO Dashboard
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def api_digitization_requests(request):
    """Get digitization requests for VRO"""
    if request.user.user_type != 'VRO':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    requests = DigitizationRequest.objects.filter(initiated_by=request.user)
    data = []
    
    for req in requests:
        data.append({
            'id': str(req.id),
            'ulpid': req.ulpid,
            'status': req.status,
            'initiated_at': req.initiated_at.isoformat(),
            'owner_name': req.owner_name,
            'owner_mobile': req.owner_mobile
        })
    
    return JsonResponse({'requests': data})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def api_mutation_requests(request):
    """Get mutation requests for VRO"""
    if request.user.user_type != 'VRO':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    requests = MutationRequest.objects.filter(initiated_by=request.user)
    data = []
    
    for req in requests:
        data.append({
            'id': str(req.id),
            'land_parcel_ulpid': req.land_parcel.ulpid,
            'mutation_reason': req.mutation_reason,
            'status': req.status,
            'initiated_at': req.initiated_at.isoformat(),
            'owner_consent': req.owner_consent,
            'nominee_consent': req.nominee_consent,
            'both_consented': req.both_consented
        })
    
    return JsonResponse({'requests': data})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def api_consent_status(request):
    """Get consent status panel data"""
    if request.user.user_type != 'VRO':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    # Get all pending mutation requests
    mutations = MutationRequest.objects.filter(
        initiated_by=request.user,
        status__in=['PENDING_CONSENT', 'OWNER_APPROVED', 'NOMINEE_APPROVED']
    )
    
    data = []
    for mutation in mutations:
        data.append({
            'id': str(mutation.id),
            'land_parcel_ulpid': mutation.land_parcel.ulpid,
            'owner_consent': mutation.owner_consent,
            'nominee_consent': mutation.nominee_consent,
            'status': mutation.status,
            'initiated_at': mutation.initiated_at.isoformat()
        })
    
    return JsonResponse({'consent_status': data})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def api_ai_risk_advisories(request):
    """
    Return high-risk mutation advisories for dashboard display.
    AI is advisory-only: this just exposes risk scores and reasons that have already been computed.
    """
    user = request.user
    if user.user_type not in ['VRO', 'TAHSILDAR', 'RDO', 'VIGILANCE', 'ADMIN']:
        return JsonResponse({'error': 'Unauthorized'}, status=403)

    advisories = []
    # Select mutations with a relatively high AI risk score
    high_risk_mutations = MutationRequest.objects.filter(
        ai_risk_score__isnull=False
    ).order_by('-ai_risk_score')[:50]

    for m in high_risk_mutations:
        advisories.append({
            'id': str(m.id),
            'request_number': getattr(m, 'request_number', None),
            'ulpid': m.land_parcel.ulpid if m.land_parcel_id else None,
            'risk_score': float(m.ai_risk_score or 0),
            'risk_factors': m.ai_risk_explanation,
            'status': getattr(m, 'overall_status', m.status if hasattr(m, 'status') else None),
        })

    return JsonResponse({'advisories': advisories})


@csrf_exempt
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def api_consent_response(request):
    """Handle consent responses from owners/nominees via SMS/IVR/USSD with OTP"""
    try:
        mobile_number = request.POST.get('mobile_number')
        request_type = request.POST.get('request_type')
        request_id = uuid.UUID(request.POST.get('request_id'))
        response_type = request.POST.get('response_type')  # APPROVE, REJECT, ACKNOWLEDGE, CONTEST
        otp = request.POST.get('otp', '')
        
        # Find user by mobile number
        user = User.objects.filter(mobile_number=mobile_number).first()
        if not user:
            return JsonResponse({'error': 'User not found'}, status=404)
        
        # Process consent response with OTP verification
        success, processed_response = OTPService.process_consent_response(
            mobile_number, response_type, otp, str(request_id), request_type
        )
        
        if not success:
            return JsonResponse({'error': 'Failed to process consent response'}, status=400)
        
        # Create consent response
        consent = ConsentResponse.objects.create(
            user=user,
            request_type=request_type,
            request_id=request_id,
            response_type=processed_response,
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            otp_verified=True  # Simplified for demo
        )
        
        # Update the original request
        if request_type == 'mutation':
            try:
                mutation = MutationRequest.objects.get(id=request_id)
                if user == mutation.land_parcel.owner:
                    mutation.owner_consent = (processed_response == 'APPROVE')
                    mutation.owner_consent_at = timezone.now()
                elif user == mutation.land_parcel.nominee:
                    mutation.nominee_consent = (processed_response == 'APPROVE')
                    mutation.nominee_consent_at = timezone.now()
                
                # Update status if both consented
                if mutation.both_consented:
                    mutation.status = 'BOTH_APPROVED'
                    # Trigger AI risk analysis
                    # TODO: Call AI service
                
                mutation.save()
                
                return JsonResponse({
                    'success': True, 
                    'message': f'Consent recorded: {processed_response}',
                    'both_consented': mutation.both_consented
                })
                
            except MutationRequest.DoesNotExist:
                return JsonResponse({'error': 'Mutation request not found'}, status=404)
        
        return JsonResponse({'success': True, 'message': 'Consent recorded'})
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


# Legacy API Views for backward compatibility
class AssistedDigitizationRequestListCreateView(generics.ListCreateAPIView):
    """
    List and create assisted digitization requests
    """
    serializer_class = AssistedDigitizationRequestSerializer
    permission_classes = [permissions.IsAuthenticated, CanInitiateDigitization]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'overall_status', 'vro_verification_status', 
        'tahsildar_verification_status', 'final_approval_status'
    ]
    search_fields = ['request_number', 'land_parcel__ulpid']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """
        Filter based on user role and jurisdiction
        """
        user = self.request.user
        queryset = AssistedDigitizationRequest.objects.select_related(
            'land_parcel', 'requested_by', 'vro_verified_by', 
            'tahsildar_verified_by', 'final_approved_by'
        )
        
        # Filter by jurisdiction for government officials
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            jurisdiction_filter = user.get_jurisdiction_filter()
            if jurisdiction_filter:
                if 'village_code' in jurisdiction_filter:
                    queryset = queryset.filter(
                        land_parcel__survey_number__village__code=jurisdiction_filter['village_code']
                    )
                elif 'taluk_code' in jurisdiction_filter:
                    queryset = queryset.filter(
                        land_parcel__survey_number__village__taluk__code=jurisdiction_filter['taluk_code']
                    )
                elif 'revenue_division_code' in jurisdiction_filter:
                    queryset = queryset.filter(
                        land_parcel__survey_number__village__taluk__revenue_division__code=jurisdiction_filter['revenue_division_code']
                    )
        
        # VROs see requests pending their verification
        if user.user_type == 'VRO':
            queryset = queryset.filter(
                models.Q(vro_verification_status__in=['PENDING', 'REQUIRES_CLARIFICATION']) |
                models.Q(requested_by=user)
            )
        
        # Tahsildars see requests pending their verification
        elif user.user_type == 'TAHSILDAR':
            queryset = queryset.filter(
                models.Q(tahsildar_verification_status__in=['PENDING', 'REQUIRES_CLARIFICATION']) |
                models.Q(requested_by=user)
            )
        
        # RDOs and Admins see all requests in their jurisdiction
        elif user.user_type in ['RDO', 'ADMIN']:
            pass  # Already filtered by jurisdiction
        
        return queryset
    
    def perform_create(self, serializer):
        """
        Create digitization request with proper validation
        """
        user = self.request.user
        land_parcel = serializer.validated_data['land_parcel']
        
        # Check if digitization request already exists
        if AssistedDigitizationRequest.objects.filter(
            land_parcel=land_parcel,
            overall_status__in=['INITIATED', 'VRO_PENDING', 'TAHSILDAR_PENDING', 'FINAL_PENDING']
        ).exists():
            raise serializers.ValidationError(
                "Digitization request already exists for this land parcel"
            )
        
        # Create request
        serializer.save(
            requested_by=user,
            requester_designation=user.get_full_name()
        )
        
        # Log creation
        from apps.audit.utils import log_workflow_action
        log_workflow_action(
            user=user,
            action='DIGITIZATION_REQUEST_CREATED',
            workflow_object=serializer.instance,
            details={
                'request_number': serializer.instance.request_number,
                'ulpid': land_parcel.ulpid
            }
        )


class AssistedDigitizationRequestDetailView(generics.RetrieveUpdateAPIView):
    """
    Retrieve, update assisted digitization request
    """
    serializer_class = AssistedDigitizationRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return AssistedDigitizationRequest.objects.select_related(
            'land_parcel', 'requested_by', 'vro_verified_by', 
            'tahsildar_verified_by', 'final_approved_by'
        )
    
    def update(self, request, *args, **kwargs):
        """
        Update digitization request with role-based permissions
        """
        user = request.user
        digitization_request = self.get_object()
        
        # Check if user can edit this request
        if not digitization_request.can_be_edited_by(user):
            return Response(
                {'error': 'You do not have permission to edit this request'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Process based on user role
        if user.user_type == 'VRO':
            return self._handle_vro_update(request, digitization_request)
        elif user.user_type == 'TAHSILDAR':
            return self._handle_tahsildar_update(request, digitization_request)
        elif user.user_type in ['RDO', 'ADMIN']:
            return self._handle_final_approval(request, digitization_request)
        
        return super().update(request, *args, **kwargs)
    
    def _handle_vro_update(self, request, digitization_request):
        """Handle VRO verification update"""
        action = request.data.get('action')
        remarks = request.data.get('remarks', '')
        
        if action == 'verify':
            digitization_request.vro_verification_status = 'VERIFIED'
            digitization_request.vro_verified_by = request.user
            digitization_request.vro_verification_date = timezone.now()
            digitization_request.vro_remarks = remarks
            
            # Auto-submit to Tahsildar
            digitization_request.tahsildar_verification_status = 'SUBMITTED'
            
        elif action == 'reject':
            digitization_request.vro_verification_status = 'REJECTED'
            digitization_request.vro_verified_by = request.user
            digitization_request.vro_verification_date = timezone.now()
            digitization_request.vro_remarks = remarks
            digitization_request.overall_status = 'REJECTED'
            
        elif action == 'request_clarification':
            digitization_request.vro_verification_status = 'REQUIRES_CLARIFICATION'
            digitization_request.vro_verified_by = request.user
            digitization_request.vro_verification_date = timezone.now()
            digitization_request.vro_remarks = remarks
        
        digitization_request.save()
        
        # Send alerts if needed
        if action in ['verify', 'reject']:
            AlertService.send_digitization_alert(digitization_request, action)
        
        return Response({'message': f'VRO {action} completed successfully'})
    
    def _handle_tahsildar_update(self, request, digitization_request):
        """Handle Tahsildar verification update"""
        action = request.data.get('action')
        remarks = request.data.get('remarks', '')
        
        if action == 'verify':
            digitization_request.tahsildar_verification_status = 'VERIFIED'
            digitization_request.tahsildar_verified_by = request.user
            digitization_request.tahsildar_verification_date = timezone.now()
            digitization_request.tahsildar_remarks = remarks
            
            # Auto-submit for final approval
            digitization_request.final_approval_status = 'PENDING'
            
        elif action == 'reject':
            digitization_request.tahsildar_verification_status = 'REJECTED'
            digitization_request.tahsildar_verified_by = request.user
            digitization_request.tahsildar_verification_date = timezone.now()
            digitization_request.tahsildar_remarks = remarks
            digitization_request.overall_status = 'REJECTED'
            
        elif action == 'request_clarification':
            digitization_request.tahsildar_verification_status = 'REQUIRES_CLARIFICATION'
            digitization_request.tahsildar_verified_by = request.user
            digitization_request.tahsildar_verification_date = timezone.now()
            digitization_request.tahsildar_remarks = remarks
        
        digitization_request.save()
        
        # Send alerts if needed
        if action in ['verify', 'reject']:
            AlertService.send_digitization_alert(digitization_request, action)
        
        return Response({'message': f'Tahsildar {action} completed successfully'})
    
    def _handle_final_approval(self, request, digitization_request):
        """Handle final approval update"""
        action = request.data.get('action')
        remarks = request.data.get('remarks', '')
        
        if action == 'approve':
            digitization_request.final_approval_status = 'APPROVED'
            digitization_request.final_approved_by = request.user
            digitization_request.final_approval_date = timezone.now()
            digitization_request.final_approval_remarks = remarks
            digitization_request.overall_status = 'APPROVED'
            
            # Activate land parcel
            land_parcel = digitization_request.land_parcel
            land_parcel.is_digitized = True
            land_parcel.is_verified = True
            land_parcel.verification_level = 'FINAL_VERIFIED'
            land_parcel.save()
            
        elif action == 'reject':
            digitization_request.final_approval_status = 'REJECTED'
            digitization_request.final_approved_by = request.user
            digitization_request.final_approval_date = timezone.now()
            digitization_request.final_approval_remarks = remarks
            digitization_request.overall_status = 'REJECTED'
        
        digitization_request.save()
        
        # Send alerts
        AlertService.send_digitization_alert(digitization_request, action)
        
        return Response({'message': f'Final {action} completed successfully'})


class MutationRequestListCreateView(generics.ListCreateAPIView):
    """
    List and create mutation requests
    """
    serializer_class = MutationRequestSerializer
    permission_classes = [permissions.IsAuthenticated, CanInitiateMutation]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'overall_status', 'mutation_type', 'owner_consent_status',
        'nominee_consent_status', 'vro_review_status', 'tahsildar_review_status'
    ]
    search_fields = ['mutation_number', 'land_parcel__ulpid']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """
        Filter based on user role and jurisdiction
        """
        user = self.request.user
        queryset = MutationRequest.objects.select_related(
            'land_parcel', 'current_owner', 'proposed_owner',
            'initiated_by', 'vro_reviewed_by', 'tahsildar_reviewed_by', 'final_approved_by'
        )
        
        # Filter by jurisdiction for government officials
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            jurisdiction_filter = user.get_jurisdiction_filter()
            if jurisdiction_filter:
                if 'village_code' in jurisdiction_filter:
                    queryset = queryset.filter(
                        land_parcel__survey_number__village__code=jurisdiction_filter['village_code']
                    )
                elif 'taluk_code' in jurisdiction_filter:
                    queryset = queryset.filter(
                        land_parcel__survey_number__village__taluk__code=jurisdiction_filter['taluk_code']
                    )
                elif 'revenue_division_code' in jurisdiction_filter:
                    queryset = queryset.filter(
                        land_parcel__survey_number__village__taluk__revenue_division__code=jurisdiction_filter['revenue_division_code']
                    )
        
        # Land owners see their own mutation requests
        elif user.user_type == 'LAND_OWNER':
            queryset = queryset.filter(
                models.Q(current_owner=user) | models.Q(proposed_owner=user)
            )
        
        return queryset
    
    def perform_create(self, serializer):
        """
        Create mutation request with AI risk assessment
        """
        user = self.request.user
        land_parcel = serializer.validated_data['land_parcel']
        
        # Check if mutation request already exists for this land parcel
        if MutationRequest.objects.filter(
            land_parcel=land_parcel,
            overall_status__in=['INITIATED', 'CONSENT_PENDING', 'OFFICER_REVIEW']
        ).exists():
            raise serializers.ValidationError(
                "Mutation request already exists for this land parcel"
            )
        
        # Create mutation request
        mutation_request = serializer.save(initiated_by=user)
        
        # Perform AI risk assessment
        MutationService.perform_fraud_risk_assessment(mutation_request)
        
        # Initiate owner consent process
        MutationService.initiate_owner_consent(mutation_request)
        
        # Log creation
        from apps.audit.utils import log_workflow_action
        log_workflow_action(
            user=user,
            action='MUTATION_REQUEST_CREATED',
            workflow_object=mutation_request,
            details={
                'mutation_number': mutation_request.mutation_number,
                'ulpid': land_parcel.ulpid,
                'mutation_type': mutation_request.mutation_type
            }
        )


class MutationRequestDetailView(generics.RetrieveUpdateAPIView):
    """
    Retrieve, update mutation request
    """
    serializer_class = MutationRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return MutationRequest.objects.select_related(
            'land_parcel', 'current_owner', 'proposed_owner',
            'initiated_by', 'vro_reviewed_by', 'tahsildar_reviewed_by', 'final_approved_by'
        )
    
    def update(self, request, *args, **kwargs):
        """
        Update mutation request based on user role
        """
        user = request.user
        mutation_request = self.get_object()
        
        # Handle different user roles
        if user.user_type == 'VRO':
            return self._handle_vro_review(request, mutation_request)
        elif user.user_type == 'TAHSILDAR':
            return self._handle_tahsildar_review(request, mutation_request)
        elif user.user_type in ['RDO', 'ADMIN']:
            return self._handle_final_approval(request, mutation_request)
        
        return super().update(request, *args, **kwargs)
    
    def _handle_vro_review(self, request, mutation_request):
        """Handle VRO review"""
        action = request.data.get('action')
        remarks = request.data.get('remarks', '')
        
        if action == 'approve':
            mutation_request.vro_review_status = 'APPROVED'
            mutation_request.vro_reviewed_by = request.user
            mutation_request.vro_review_date = timezone.now()
            mutation_request.vro_review_remarks = remarks
            
        elif action == 'reject':
            mutation_request.vro_review_status = 'REJECTED'
            mutation_request.vro_reviewed_by = request.user
            mutation_request.vro_review_date = timezone.now()
            mutation_request.vro_review_remarks = remarks
            mutation_request.overall_status = 'REJECTED'
            
        elif action == 'escalate':
            mutation_request.vro_review_status = 'ESCALATED'
            mutation_request.vro_reviewed_by = request.user
            mutation_request.vro_review_date = timezone.now()
            mutation_request.vro_review_remarks = remarks
        
        mutation_request.save()
        
        return Response({'message': f'VRO {action} completed successfully'})
    
    def _handle_tahsildar_review(self, request, mutation_request):
        """Handle Tahsildar review"""
        action = request.data.get('action')
        remarks = request.data.get('remarks', '')
        
        if action == 'approve':
            mutation_request.tahsildar_review_status = 'APPROVED'
            mutation_request.tahsildar_reviewed_by = request.user
            mutation_request.tahsildar_review_date = timezone.now()
            mutation_request.tahsildar_review_remarks = remarks
            
        elif action == 'reject':
            mutation_request.tahsildar_review_status = 'REJECTED'
            mutation_request.tahsildar_reviewed_by = request.user
            mutation_request.tahsildar_review_date = timezone.now()
            mutation_request.tahsildar_review_remarks = remarks
            mutation_request.overall_status = 'REJECTED'
            
        elif action == 'escalate':
            mutation_request.tahsildar_review_status = 'ESCALATED'
            mutation_request.tahsildar_reviewed_by = request.user
            mutation_request.tahsildar_review_date = timezone.now()
            mutation_request.tahsildar_review_remarks = remarks
        
        mutation_request.save()
        
        return Response({'message': f'Tahsildar {action} completed successfully'})
    
    def _handle_final_approval(self, request, mutation_request):
        """Handle final approval"""
        action = request.data.get('action')
        remarks = request.data.get('remarks', '')
        
        if action == 'approve':
            mutation_request.final_approval_status = 'APPROVED'
            mutation_request.final_approved_by = request.user
            mutation_request.final_approval_date = timezone.now()
            mutation_request.final_approval_remarks = remarks
            mutation_request.overall_status = 'APPROVED'
            mutation_request.effective_date = timezone.now()
            
            # Update land parcel ownership
            MutationService.execute_mutation(mutation_request)
            
        elif action == 'reject':
            mutation_request.final_approval_status = 'REJECTED'
            mutation_request.final_approved_by = request.user
            mutation_request.final_approval_date = timezone.now()
            mutation_request.final_approval_remarks = remarks
            mutation_request.overall_status = 'REJECTED'
        
        mutation_request.save()
        
        # Send alerts
        AlertService.send_mutation_alert(mutation_request, action)
        
        return Response({'message': f'Final {action} completed successfully'})


class BlockingRequestListCreateView(generics.ListCreateAPIView):
    """
    List and create blocking requests
    """
    serializer_class = BlockingRequestSerializer
    permission_classes = [permissions.IsAuthenticated, CanInitiateBlocking]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'status', 'blocking_reason'
    ]
    search_fields = ['id', 'land_parcel__ulpid']
    ordering = ['-initiated_at']
    
    def get_queryset(self):
        """
        Filter based on user role and jurisdiction
        """
        user = self.request.user
        queryset = BlockingRequest.objects.select_related(
            'land_parcel', 'initiated_by'
        )
        
        # Filter by jurisdiction for government officials
        if user.user_type in ['TAHSILDAR', 'RDO']:
            jurisdiction_filter = user.get_jurisdiction_filter()
            if jurisdiction_filter:
                if 'village_code' in jurisdiction_filter:
                    queryset = queryset.filter(
                        land_parcel__survey_number__village__code=jurisdiction_filter['village_code']
                    )
                elif 'taluk_code' in jurisdiction_filter:
                    queryset = queryset.filter(
                        land_parcel__survey_number__village__taluk__code=jurisdiction_filter['taluk_code']
                    )
                elif 'revenue_division_code' in jurisdiction_filter:
                    queryset = queryset.filter(
                        land_parcel__survey_number__village__taluk__revenue_division__code=jurisdiction_filter['revenue_division_code']
                    )
        
        return queryset
    
    def perform_create(self, serializer):
        """
        Create blocking request with mandatory alerts
        """
        user = self.request.user
        land_parcel = serializer.validated_data['land_parcel']
        
        # Create blocking request
        blocking_request = serializer.save(requested_by=user)
        
        # Send mandatory owner and nominee alerts
        BlockingService.send_mandatory_alerts(blocking_request)
        
        # Log creation
        from apps.audit.utils import log_workflow_action
        log_workflow_action(
            user=user,
            action='BLOCKING_REQUEST_CREATED',
            workflow_object=blocking_request,
            details={
                'blocking_number': blocking_request.blocking_number,
                'ulpid': land_parcel.ulpid,
                'blocking_reason': blocking_request.blocking_reason
            }
        )


class BlockingRequestDetailView(generics.RetrieveUpdateAPIView):
    """
    Retrieve, update blocking request
    """
    serializer_class = BlockingRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return BlockingRequest.objects.select_related(
            'land_parcel', 'initiated_by'
        )
    
    def update(self, request, *args, **kwargs):
        """
        Update blocking request based on user role
        """
        user = request.user
        blocking_request = self.get_object()
        
        # Handle different user roles
        if user.user_type == 'TAHSILDAR':
            return self._handle_tahsildar_approval(request, blocking_request)
        elif user.user_type == 'RDO':
            return self._handle_rdo_approval(request, blocking_request)
        elif user.user_type in ['ADMIN']:
            return self._handle_final_approval(request, blocking_request)
        
        return super().update(request, *args, **kwargs)
    
    def _handle_tahsildar_approval(self, request, blocking_request):
        """Handle Tahsildar approval"""
        action = request.data.get('action')
        remarks = request.data.get('remarks', '')
        
        if action == 'approve':
            blocking_request.tahsildar_approval_status = 'APPROVED'
            blocking_request.tahsildar_approved_by = request.user
            blocking_request.tahsildar_approval_date = timezone.now()
            blocking_request.tahsildar_remarks = remarks
            
        elif action == 'reject':
            blocking_request.tahsildar_approval_status = 'REJECTED'
            blocking_request.tahsildar_approved_by = request.user
            blocking_request.tahsildar_approval_date = timezone.now()
            blocking_request.tahsildar_remarks = remarks
            blocking_request.overall_status = 'REJECTED'
            
        elif action == 'escalate':
            blocking_request.tahsildar_approval_status = 'ESCALATED'
            blocking_request.tahsildar_approved_by = request.user
            blocking_request.tahsildar_approval_date = timezone.now()
            blocking_request.tahsildar_remarks = remarks
        
        blocking_request.save()
        
        return Response({'message': f'Tahsildar {action} completed successfully'})
    
    def _handle_rdo_approval(self, request, blocking_request):
        """Handle RDO approval"""
        action = request.data.get('action')
        remarks = request.data.get('remarks', '')
        
        if action == 'approve':
            blocking_request.rdo_approval_status = 'APPROVED'
            blocking_request.rdo_approved_by = request.user
            blocking_request.rdo_approval_date = timezone.now()
            blocking_request.rdo_remarks = remarks
            
        elif action == 'reject':
            blocking_request.rdo_approval_status = 'REJECTED'
            blocking_request.rdo_approved_by = request.user
            blocking_request.rdo_approval_date = timezone.now()
            blocking_request.rdo_remarks = remarks
            blocking_request.overall_status = 'REJECTED'
            
        elif action == 'escalate':
            blocking_request.rdo_approval_status = 'ESCALATED'
            blocking_request.rdo_approved_by = request.user
            blocking_request.rdo_approval_date = timezone.now()
            blocking_request.rdo_remarks = remarks
        
        blocking_request.save()
        
        return Response({'message': f'RDO {action} completed successfully'})
    
    def _handle_final_approval(self, request, blocking_request):
        """Handle final approval and implementation"""
        action = request.data.get('action')
        remarks = request.data.get('remarks', '')
        
        if action == 'approve':
            blocking_request.final_approval_status = 'APPROVED'
            blocking_request.final_approved_by = request.user
            blocking_request.final_approval_date = timezone.now()
            blocking_request.final_approval_remarks = remarks
            blocking_request.overall_status = 'APPROVED'
            
            # Implement the block
            BlockingService.implement_block(blocking_request, request.user)
            
        elif action == 'reject':
            blocking_request.final_approval_status = 'REJECTED'
            blocking_request.final_approved_by = request.user
            blocking_request.final_approval_date = timezone.now()
            blocking_request.final_approval_remarks = remarks
            blocking_request.overall_status = 'REJECTED'
        
        blocking_request.save()
        
        # Send alerts
        AlertService.send_blocking_alert(blocking_request, action)
        
        return Response({'message': f'Final {action} completed successfully'})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def submit_consent(request, mutation_number):
    """
    Submit owner/nominee consent for mutation
    """
    user = request.user
    mutation_request = get_object_or_404(MutationRequest, mutation_number=mutation_number)
    
    consent_type = request.data.get('consent_type')  # 'owner' or 'nominee'
    consent_value = request.data.get('consent')  # 'consented' or 'rejected'
    consent_method = request.data.get('method', 'SMS')
    
    if consent_type == 'owner':
        if mutation_request.current_owner != user:
            return Response(
                {'error': 'You are not the owner of this land parcel'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        mutation_request.owner_consent_status = consent_value.upper()
        mutation_request.owner_consent_date = timezone.now()
        mutation_request.owner_consent_method = consent_method
        
    elif consent_type == 'nominee':
        # Check if user is an active nominee
        if not mutation_request.land_parcel.get_active_nominees().filter(nominee=user).exists():
            return Response(
                {'error': 'You are not an active nominee for this land parcel'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        mutation_request.nominee_consent_status = consent_value.upper()
        mutation_request.nominee_consent_date = timezone.now()
        mutation_request.nominee_consent_method = consent_method
    
    mutation_request.save()
    
    # Log consent
    from apps.audit.utils import log_workflow_action
    log_workflow_action(
        user=user,
        action=f'{consent_type.upper()}_CONSENT_SUBMITTED',
        workflow_object=mutation_request,
        details={
            'consent_value': consent_value,
            'consent_method': consent_method
        }
    )
    
    return Response({'message': f'{consent_type.title()} consent submitted successfully'})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def api_blocking_request(request):
    """
    API endpoint for creating blocking requests from VRO dashboard
    """
    if request.user.user_type != 'VRO':
        return Response({'error': 'Only VRO users can initiate blocking'}, status=403)
    
    try:
        # Get form data
        ulpid = request.POST.get('ulpid')
        blocking_reason = request.POST.get('blocking_reason')
        written_justification = request.POST.get('written_justification')
        legal_reference_number = request.POST.get('legal_reference_number', '')
        
        print(f"Blocking request data: {ulpid}, {blocking_reason}, {written_justification}")
        
        if not ulpid or not blocking_reason or not written_justification:
            return Response({'error': 'ULPID, blocking reason, and justification are required'}, status=400)
        
        # Get land parcel
        from apps.land_registry.models import LandParcel
        try:
            land_parcel = LandParcel.objects.get(ulpid=ulpid)
            print(f"Found land parcel: {land_parcel.ulpid}, owner: {land_parcel.current_owner.mobile_number}")
        except LandParcel.DoesNotExist:
            return Response({'error': f'Land parcel with ULPID {ulpid} not found'}, status=404)
        
        # Create blocking request with correct field names
        blocking = BlockingRequest.objects.create(
            land_parcel=land_parcel,
            blocking_reason=blocking_reason,
            written_justification=written_justification,
            legal_reference_number=legal_reference_number,
            initiated_by=request.user,
            status='PROPOSED'
        )
        
        print(f"Created blocking request: {blocking.id}")
        
        # Handle file uploads
        if 'court_order' in request.FILES:
            blocking.court_order = request.FILES['court_order']
            print("Court order uploaded")
        if 'dispute_documentation' in request.FILES:
            blocking.dispute_documentation = request.FILES['dispute_documentation']
            print("Dispute documentation uploaded")
        
        blocking.save()
        print(f"Blocking request saved: {blocking.id}")
        
        # CRITICAL: Send alerts to Owner, Nominee, AND Tahsildar
        try:
            GlobalAlertService.send_blocking_alert(land_parcel, request.user, blocking_reason)
            print("Alerts sent successfully")
        except Exception as alert_error:
            print(f"Alert error: {str(alert_error)}")
            # Continue even if alert fails
        
        # Create workflow notification for tracking
        try:
            from .services import WorkflowService
            WorkflowService.notify_blocking_initiated(blocking, request.user)
            print("Workflow notification sent")
        except Exception as workflow_error:
            logger.error(f"Workflow notification error: {str(workflow_error)}")
        
        return Response({
            'message': f'Blocking request {blocking.id} proposed! Owner, nominee, and Tahsildar notified.',
            'blocking_id': str(blocking.id),
            'status': 'PROPOSED'
        }, status=201)
        
    except Exception as e:
        logger.error(f"Error creating blocking request: {str(e)}")
        import traceback
        traceback.print_exc()
        return Response({'error': f'Error creating blocking request: {str(e)}'}, status=500)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def contest_blocking(request, blocking_number):
    """
    Contest a record blocking request
    """
    user = request.user
    blocking_request = get_object_or_404(RecordBlockingRequest, blocking_number=blocking_number)
    
    if not blocking_request.can_be_contested():
        return Response(
            {'error': 'This blocking request cannot be contested'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Check if user is owner or nominee
    if blocking_request.land_parcel.current_owner != user:
        if not blocking_request.land_parcel.get_active_nominees().filter(nominee=user).exists():
            return Response(
                {'error': 'You are not the owner or nominee of this land parcel'},
                status=status.HTTP_403_FORBIDDEN
            )
    
    contest_details = request.data.get('contest_details')
    
    blocking_request.contest_submitted = True
    blocking_request.contest_details = contest_details
    blocking_request.contest_date = timezone.now()
    blocking_request.contest_status = 'PENDING'
    blocking_request.save()
    
    # Log contest
    from apps.audit.utils import log_workflow_action
    log_workflow_action(
        user=user,
        action='BLOCKING_CONTESTED',
        workflow_object=blocking_request,
        details={'contest_details': contest_details}
    )
    
    return Response({'message': 'Blocking request contested successfully'})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def workflow_statistics(request):
    """
    Get workflow statistics for user's jurisdiction
    """
    user = request.user
    
    stats = {
        'digitization': WorkflowService.get_digitization_stats(user),
        'mutations': WorkflowService.get_mutation_stats(user),
        'blocking': WorkflowService.get_blocking_stats(user),
    }
    
    return Response(stats)
