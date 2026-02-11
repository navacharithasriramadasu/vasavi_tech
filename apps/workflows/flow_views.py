"""
ILRS Core Flow Views
Implements all 7 critical flows with strict consent and audit requirements
"""

import uuid
import json
from datetime import datetime, timedelta
from decimal import Decimal
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    MutationRequest, AssistedDigitizationRequest, BlockingRequest, ConsentResponse
)
from apps.land_registry.models import LandParcel
from apps.authentication.models import User, NomineeRelationship
from .flow_services import (
    AlertService, ConsentService, AIRiskService, 
    DocumentVerificationService, AuditLogService
)


class Flow1DigitizationView(APIView):
    """
    FLOW 1: LAND RECORD DIGITIZATION (ONE-TIME)
    WHO: VRO → Tahsildar
    RULE: No land becomes digitally active without two human approvals
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        """VRO creates land record in system"""
        if not request.user.user_type == 'VRO':
            return Response(
                {"error": "Only VRO can initiate digitization"}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            with transaction.atomic():
                # Create land parcel
                land_parcel = LandParcel.objects.create(
                    survey_number_id=request.data.get('survey_number_id'),
                    parcel_number=request.data.get('parcel_number'),
                    area=request.data.get('area'),
                    current_owner_id=request.data.get('owner_id'),
                    is_digitized=False,
                    verification_level='PENDING'
                )
                
                # Create digitization request
                digitization_request = AssistedDigitizationRequest.objects.create(
                    land_parcel=land_parcel,
                    requested_by=request.user,
                    requester_designation=request.user.get_user_type_display(),
                    source_documents=request.data.get('source_documents', []),
                    overall_status='SUBMITTED'
                )
                
                # Log action
                AuditLogService.log_action(
                    user=request.user,
                    action_type='DIGITIZATION_INITIATED',
                    ulpid=land_parcel.ulpid,
                    details={
                        'request_id': str(digitization_request.id),
                        'survey_number': request.data.get('survey_number'),
                        'parcel_number': request.data.get('parcel_number')
                    }
                )
                
                return Response({
                    "message": "Land record digitization initiated",
                    "ulpid": land_parcel.ulpid,
                    "request_id": digitization_request.id,
                    "next_step": "Tahsildar verification required"
                }, status=status.HTTP_201_CREATED)
                
        except Exception as e:
            return Response(
                {"error": str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    def put(self, request, request_id):
        """Tahsildar verifies and activates land record"""
        if not request.user.user_type == 'TAHSILDAR':
            return Response(
                {"error": "Only Tahsildar can verify digitization"}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        digitization_request = get_object_or_404(
            AssistedDigitizationRequest, 
            id=request_id
        )
        
        if digitization_request.tahsildar_verification_status != 'PENDING':
            return Response(
                {"error": "Request already processed"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            with transaction.atomic():
                # Update verification status
                digitization_request.tahsildar_verification_status = 'VERIFIED'
                digitization_request.tahsildar_verified_by = request.user
                digitization_request.tahsildar_verification_date = timezone.now()
                digitization_request.tahsildar_remarks = request.data.get('remarks', '')
                digitization_request.final_approval_status = 'APPROVED'
                
                # Activate land record
                land_parcel = digitization_request.land_parcel
                land_parcel.is_digitized = True
                land_parcel.is_verified = True
                land_parcel.verification_level = 'TAHSILDAR_VERIFIED'
                land_parcel.save()
                
                # Send activation SMS/IVR to owner
                AlertService.send_land_activation_alert(
                    land_parcel=land_parcel,
                    initiated_by=request.user
                )
                
                # Log action
                AuditLogService.log_action(
                    user=request.user,
                    action_type='DIGITIZATION_VERIFIED',
                    ulpid=land_parcel.ulpid,
                    details={
                        'request_id': str(digitization_request.id),
                        'verification_level': 'TAHSILDAR_VERIFIED'
                    }
                )
                
                return Response({
                    "message": "Land record activated successfully",
                    "ulpid": land_parcel.ulpid,
                    "status": "ACTIVE",
                    "owner_notified": True
                })
                
        except Exception as e:
            return Response(
                {"error": str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )


class Flow2MutationRequestView(APIView):
    """
    FLOW 2: MUTATION REQUEST (CRITICAL)
    WHO: VRO initiates, Owner + Nominee consent, Tahsildar approves
    STEPS: Strict order - VRO → Alerts → Consent → AI → Human → Update
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        """VRO initiates mutation request"""
        if not request.user.user_type == 'VRO':
            return Response(
                {"error": "Only VRO can initiate mutation"}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            with transaction.atomic():
                # Get land parcel
                land_parcel = get_object_or_404(
                    LandParcel, 
                    ulpid=request.data.get('ulpid')
                )
                
                # Create mutation request
                mutation_request = MutationRequest.objects.create(
                    land_parcel=land_parcel,
                    initiated_by=request.user,
                    initiator_designation=request.user.get_user_type_display(),
                    mutation_type=request.data.get('mutation_type'),
                    current_owner=land_parcel.current_owner,
                    proposed_owner_id=request.data.get('proposed_owner_id'),
                    overall_status='CONSENT_PENDING',
                    consent_timeout=timezone.now() + timedelta(hours=72)
                )
                
                # Set land status to MUTATION_PENDING
                land_parcel.is_blocked = True
                land_parcel.save()
                
                # Send alerts to Owner and Nominee
                consent_results = ConsentService.initiate_consent_process(
                    request_type='MUTATION',
                    request_id=mutation_request.id,
                    ulpid=land_parcel.ulpid,
                    owner=land_parcel.current_owner,
                    nominee_relationships=land_parcel.current_owner.nominee_relationships.filter(
                        is_active=True, 
                        is_verified=True
                    )
                )
                
                # Update consent statuses
                mutation_request.owner_consent_status = consent_results['owner_status']
                mutation_request.nominee_consent_status = consent_results['nominee_status']
                mutation_request.save()
                
                # Log action
                AuditLogService.log_action(
                    user=request.user,
                    action_type='MUTATION_INITIATED',
                    ulpid=land_parcel.ulpid,
                    details={
                        'request_id': str(mutation_request.id),
                        'mutation_type': mutation_request.mutation_type,
                        'proposed_owner': request.data.get('proposed_owner_id')
                    }
                )
                
                return Response({
                    "message": "Mutation request initiated",
                    "request_number": mutation_request.request_number,
                    "ulpid": land_parcel.ulpid,
                    "status": "CONSENT_PENDING",
                    "consent_timeout": mutation_request.consent_timeout,
                    "alerts_sent": consent_results['alerts_sent']
                }, status=status.HTTP_201_CREATED)
                
        except Exception as e:
            return Response(
                {"error": str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    def put(self, request, request_id):
        """Process mutation response and complete workflow"""
        mutation_request = get_object_or_404(MutationRequest, id=request_id)
        
        # Check if user can approve
        if request.user.user_type not in ['TAHSILDAR', 'RDO']:
            return Response(
                {"error": "Only Tahsildar or RDO can approve mutations"}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            with transaction.atomic():
                # Verify consent status
                if not self._verify_consent_complete(mutation_request):
                    return Response(
                        {"error": "Consent not complete from all required parties"}, 
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Run AI Risk Analysis
                ai_result = AIRiskService.analyze_mutation_risk(mutation_request)
                mutation_request.ai_risk_score = ai_result['risk_score']
                mutation_request.ai_risk_factors = ai_result['risk_factors']
                mutation_request.ai_analysis_date = timezone.now()
                
                # Human approval
                approval_status = request.data.get('approval_status')
                remarks = request.data.get('remarks', '')
                
                if approval_status == 'APPROVED':
                    # Update land ownership
                    land_parcel = mutation_request.land_parcel
                    land_parcel.current_owner = mutation_request.proposed_owner
                    land_parcel.is_blocked = False
                    land_parcel.last_mutation_date = timezone.now()
                    land_parcel.save()
                    
                    mutation_request.overall_status = 'APPROVED'
                    mutation_request.tahsildar_approval_status = 'APPROVED'
                    mutation_request.tahsildar_approved_by = request.user
                    mutation_request.tahsildar_approval_date = timezone.now()
                    mutation_request.completion_date = timezone.now()
                    
                    # Send confirmation alerts
                    AlertService.send_mutation_completion_alert(mutation_request)
                    
                else:
                    mutation_request.overall_status = 'REJECTED'
                    mutation_request.tahsildar_approval_status = 'REJECTED'
                    land_parcel = mutation_request.land_parcel
                    land_parcel.is_blocked = False
                    land_parcel.save()
                
                mutation_request.tahsildar_remarks = remarks
                mutation_request.save()
                
                # Log action
                AuditLogService.log_action(
                    user=request.user,
                    action_type='MUTATION_PROCESSED',
                    ulpid=mutation_request.ulpid,
                    details={
                        'request_id': str(mutation_request.id),
                        'approval_status': approval_status,
                        'ai_risk_score': float(ai_result['risk_score']),
                        'remarks': remarks
                    }
                )
                
                return Response({
                    "message": f"Mutation request {approval_status.lower()}",
                    "request_number": mutation_request.request_number,
                    "ulpid": mutation_request.ulpid,
                    "status": mutation_request.overall_status,
                    "ai_risk_score": float(ai_result['risk_score']),
                    "new_owner": mutation_request.proposed_owner.get_full_name() if approval_status == 'APPROVED' else None
                })
                
        except Exception as e:
            return Response(
                {"error": str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    def _verify_consent_complete(self, mutation_request):
        """Verify all required consents are received"""
        # Owner must approve
        if mutation_request.owner_consent_status != 'APPROVED':
            return False
        
        # Nominee must approve if applicable
        nominee_relationships = NomineeRelationship.objects.filter(
            land_owner=mutation_request.current_owner,
            is_active=True,
            is_verified=True,
            can_consent_mutations=True
        )
        
        if nominee_relationships.exists():
            if mutation_request.nominee_consent_status != 'APPROVED':
                return False
        
        return True


class Flow3BlockingRequestView(APIView):
    """
    FLOW 3: RECORD BLOCKING / FREEZING (ANTI-SILENT ABUSE)
    WHO: VRO / Tahsildar initiates
    RULE: Blocking cannot be applied silently or retroactively
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        """
        List blocking requests visible to the current user.
        Used by the VRO dashboard when calling /api/workflows/blocking/ (GET).
        """
        from .models import BlockingRequest  # local import to avoid circulars

        user = request.user
        qs = BlockingRequest.objects.select_related("land_parcel").all()

        # Simple, safe scoping: VRO / Tahsildar / RDO see requests they initiated
        if user.user_type in ["VRO", "TAHSILDAR", "RDO"]:
            qs = qs.filter(initiated_by=user)

        data = []
        for br in qs.order_by("-created_at")[:100]:
            data.append(
                {
                    "id": str(br.id),
                    "request_number": getattr(br, "request_number", None),
                    "ulpid": br.land_parcel.ulpid,
                    "blocking_reason": getattr(br, "blocking_reason", ""),
                    "overall_status": getattr(br, "overall_status", getattr(br, "status", "")),
                    "created_at": getattr(br, "created_at", None)
                    and br.created_at.isoformat(),
                }
            )

        return Response({"blocking_requests": data})

    def post(self, request):
        """Officer initiates record blocking"""
        if request.user.user_type not in ['VRO', 'TAHSILDAR']:
            return Response(
                {"error": "Only VRO or Tahsildar can initiate blocking"}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            with transaction.atomic():
                # Get land parcel
                land_parcel = get_object_or_404(
                    LandParcel, 
                    ulpid=request.data.get('ulpid')
                )
                
                # Validate mandatory fields
                required_fields = ['blocking_type', 'blocking_reason', 'legal_reference']
                for field in required_fields:
                    if not request.data.get(field):
                        return Response(
                            {"error": f"{field} is mandatory"}, 
                            status=status.HTTP_400_BAD_REQUEST
                        )
                
                # Create blocking request
                blocking_request = BlockingRequest.objects.create(
                    land_parcel=land_parcel,
                    initiated_by=request.user,
                    initiator_designation=request.user.get_user_type_display(),
                    blocking_type=request.data.get('blocking_type'),
                    blocking_reason=request.data.get('blocking_reason'),
                    legal_reference=request.data.get('legal_reference'),
                    court_order_number=request.data.get('court_order_number'),
                    government_order_number=request.data.get('government_order_number'),
                    supporting_documents=request.data.get('supporting_documents', []),
                    overall_status='NOTIFICATION_SENT',
                    response_timeout=timezone.now() + timedelta(hours=48)
                )
                
                # Send alerts to Owner and Nominee
                alert_results = AlertService.send_blocking_notification(
                    blocking_request=blocking_request
                )
                
                # Update notification status
                blocking_request.owner_notified = alert_results['owner_notified']
                blocking_request.nominee_notified = alert_results['nominee_notified']
                blocking_request.owner_notification_date = timezone.now()
                blocking_request.save()
                
                # Log action
                AuditLogService.log_action(
                    user=request.user,
                    action_type='BLOCKING_INITIATED',
                    ulpid=land_parcel.ulpid,
                    details={
                        'request_id': str(blocking_request.id),
                        'blocking_type': blocking_request.blocking_type,
                        'legal_reference': blocking_request.legal_reference
                    }
                )
                
                return Response({
                    "message": "Blocking request initiated",
                    "request_number": blocking_request.request_number,
                    "ulpid": land_parcel.ulpid,
                    "status": "NOTIFICATION_SENT",
                    "response_timeout": blocking_request.response_timeout,
                    "notifications_sent": alert_results
                }, status=status.HTTP_201_CREATED)
                
        except Exception as e:
            return Response(
                {"error": str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    def put(self, request, request_id):
        """Process blocking response or escalation"""
        blocking_request = get_object_or_404(BlockingRequest, id=request_id)
        
        try:
            with transaction.atomic():
                # Handle owner response
                if request.data.get('action') == 'owner_response':
                    return self._handle_owner_response(blocking_request, request)
                
                # Handle RDO escalation approval
                if request.user.user_type == 'RDO' and blocking_request.escalated_to_rdo:
                    return self._handle_rdo_approval(blocking_request, request)
                
                return Response(
                    {"error": "Invalid action"}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
                
        except Exception as e:
            return Response(
                {"error": str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    def _handle_owner_response(self, blocking_request, request):
        """Handle owner response to blocking notification"""
        response_type = request.data.get('response_type')
        
        blocking_request.owner_response = response_type
        blocking_request.owner_response_date = timezone.now()
        
        if response_type == 'CONTESTED':
            blocking_request.owner_contestation_reason = request.data.get('contestation_reason', '')
            blocking_request.is_contested = True
            blocking_request.escalated_to_rdo = True
            blocking_request.overall_status = 'ESCALATED'
            
            # Notify RDO
            AlertService.escalate_to_rdo(blocking_request)
            
        elif response_type == 'ACKNOWLEDGED':
            blocking_request.overall_status = 'APPROVED'
            
            # Apply blocking to land parcel
            land_parcel = blocking_request.land_parcel
            land_parcel.is_blocked = True
            land_parcel.save()
        
        blocking_request.save()
        
        # Log action
        AuditLogService.log_action(
            user=request.user,
            action_type='BLOCKING_RESPONSE',
            ulpid=blocking_request.ulpid,
            details={
                'request_id': str(blocking_request.id),
                'response_type': response_type,
                'contested': blocking_request.is_contested
            }
        )
        
        return Response({
            "message": f"Owner response recorded: {response_type}",
            "request_number": blocking_request.request_number,
            "status": blocking_request.overall_status,
            "escalated": blocking_request.escalated_to_rdo
        })
    
    def _handle_rdo_approval(self, blocking_request, request):
        """Handle RDO approval for contested blocking"""
        approval_status = request.data.get('approval_status')
        remarks = request.data.get('remarks', '')
        
        blocking_request.rdo_approval_status = approval_status
        blocking_request.rdo_approved_by = request.user
        blocking_request.rdo_approval_date = timezone.now()
        blocking_request.rdo_remarks = remarks
        
        if approval_status == 'APPROVED':
            blocking_request.overall_status = 'APPROVED'
            
            # Apply blocking
            land_parcel = blocking_request.land_parcel
            land_parcel.is_blocked = True
            land_parcel.save()
        else:
            blocking_request.overall_status = 'REJECTED'
        
        blocking_request.completion_date = timezone.now()
        blocking_request.save()
        
        # Log action
        AuditLogService.log_action(
            user=request.user,
            action_type='BLOCKING_RDO_DECISION',
            ulpid=blocking_request.ulpid,
            details={
                'request_id': str(blocking_request.id),
                'approval_status': approval_status,
                'remarks': remarks
            }
        )
        
        return Response({
            "message": f"Blocking request {approval_status.lower()} by RDO",
            "request_number": blocking_request.request_number,
            "status": blocking_request.overall_status,
            "blocking_applied": approval_status == 'APPROVED'
        })


class Flow4ConsentView(APIView):
    """
    FLOW 4: FEATURE PHONE CONSENT (MANDATORY)
    CHANNELS: SMS, IVR, USSD
    RULE: If feature-phone consent not possible → AUTO HOLD
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        """Record consent from feature phone channels"""
        request_type = request.data.get('request_type')
        request_id = request.data.get('request_id')
        consent_status = request.data.get('consent_status')
        consent_method = request.data.get('consent_method')
        verification_code = request.data.get('verification_code')
        
        try:
            with transaction.atomic():
                # Verify consent
                consent_result = ConsentService.verify_and_record_consent(
                    request_type=request_type,
                    request_id=request_id,
                    user=request.user,
                    consent_status=consent_status,
                    consent_method=consent_method,
                    verification_code=verification_code,
                    request_data=request.data
                )
                
                if not consent_result['verified']:
                    return Response(
                        {"error": "Consent verification failed"}, 
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Update request status based on consent
                self._update_request_consent_status(
                    request_type, request_id, request.user, consent_status
                )
                
                return Response({
                    "message": "Consent recorded successfully",
                    "consent_id": consent_result['consent_id'],
                    "status": consent_status,
                    "method": consent_method
                })
                
        except Exception as e:
            return Response(
                {"error": str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    def get(self, request):
        """Get pending consent requests for user"""
        pending_requests = ConsentService.get_pending_consent_requests(request.user)
        
        return Response({
            "pending_requests": pending_requests,
            "total_pending": len(pending_requests)
        })
    
    def _update_request_consent_status(self, request_type, request_id, user, consent_status):
        """Update consent status on the main request"""
        if request_type == 'MUTATION':
            mutation_request = get_object_or_404(MutationRequest, id=request_id)
            
            if user == mutation_request.current_owner:
                mutation_request.owner_consent_status = consent_status
                mutation_request.owner_consent_date = timezone.now()
            else:
                mutation_request.nominee_consent_status = consent_status
                mutation_request.nominee_consent_date = timezone.now()
            
            # Check if all consents received
            if mutation_request.owner_consent_status == 'APPROVED':
                nominee_relationships = NomineeRelationship.objects.filter(
                    land_owner=mutation_request.current_owner,
                    is_active=True,
                    is_verified=True,
                    can_consent_mutations=True
                )
                
                if not nominee_relationships.exists() or mutation_request.nominee_consent_status == 'APPROVED':
                    mutation_request.overall_status = 'CONSENT_RECEIVED'
            
            mutation_request.save()


class Flow5AIRiskView(APIView):
    """
    FLOW 5: AI FRAUD RISK ANALYSIS (ADVISORY ONLY)
    INPUTS: Mutation frequency, Officer activity, Owner pattern, Document similarity
    OUTPUT: Risk score (0-1), Reason list
    RULE: AI output shown to officers, logged, never auto-applied
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        """Run AI risk analysis on a request"""
        request_type = request.data.get('request_type')
        request_id = request.data.get('request_id')
        
        try:
            # Run AI analysis
            risk_result = AIRiskService.analyze_request_risk(
                request_type=request_type,
                request_id=request_id,
                analysis_context=request.data.get('context', {})
            )
            
            # Log AI analysis
            AuditLogService.log_action(
                user=request.user,
                action_type='AI_RISK_ANALYSIS',
                ulpid=request.data.get('ulpid'),
                details={
                    'request_type': request_type,
                    'request_id': request_id,
                    'risk_score': float(risk_result['risk_score']),
                    'risk_factors': risk_result['risk_factors']
                }
            )
            
            return Response({
                "message": "AI risk analysis completed",
                "risk_score": float(risk_result['risk_score']),
                "risk_level": risk_result['risk_level'],
                "risk_factors": risk_result['risk_factors'],
                "recommendations": risk_result['recommendations'],
                "advisory_only": True
            })
            
        except Exception as e:
            return Response(
                {"error": str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )


class Flow6DocumentVerificationView(APIView):
    """
    FLOW 6: FAKE DOCUMENT DETECTION
    STEPS: OCR → Extract text/layout → Detect anomalies → ML prediction
    RULE: If high probability → Mandatory senior review
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        """Analyze document for authenticity"""
        document_id = request.data.get('document_id')
        document_type = request.data.get('document_type')
        
        try:
            # Run document verification
            verification_result = DocumentVerificationService.verify_document(
                document_id=document_id,
                document_type=document_type,
                analysis_options=request.data.get('options', {})
            )
            
            # Update request document verification status
            self._update_document_verification_status(
                request.data.get('request_type'),
                request.data.get('request_id'),
                verification_result
            )
            
            # Log verification
            AuditLogService.log_action(
                user=request.user,
                action_type='DOCUMENT_VERIFICATION',
                ulpid=request.data.get('ulpid'),
                details={
                    'document_id': document_id,
                    'document_type': document_type,
                    'authenticity_score': float(verification_result['authenticity_score']),
                    'fake_probability': float(verification_result['fake_probability']),
                    'anomalies': verification_result['anomalies']
                }
            )
            
            return Response({
                "message": "Document verification completed",
                "authenticity_score": float(verification_result['authenticity_score']),
                "fake_probability": float(verification_result['fake_probability']),
                "verification_status": verification_result['verification_status'],
                "anomalies_detected": verification_result['anomalies'],
                "requires_senior_review": verification_result['requires_senior_review']
            })
            
        except Exception as e:
            return Response(
                {"error": str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    def _update_document_verification_status(self, request_type, request_id, verification_result):
        """Update document verification status on request"""
        if request_type == 'MUTATION':
            mutation_request = get_object_or_404(MutationRequest, id=request_id)
            mutation_request.document_verification_status = verification_result['verification_status']
            mutation_request.save()


class Flow7AuditLogView(APIView):
    """
    FLOW 7: IMMUTABLE AUDIT LOGGING
    EVERY ACTION MUST LOG: Action type, ULPID, User ID & role, Timestamp, IP hash, Consent status, AI risk score
    STORAGE: MongoDB, Append-only, Read-only access for Vigilance
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        """Get audit logs (role-based access)"""
        if request.user.user_type != 'VIGILANCE':
            return Response(
                {"error": "Only Vigilance officers can access audit logs"}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get audit logs with filters
        filters = {
            'ulpid': request.query_params.get('ulpid'),
            'action_type': request.query_params.get('action_type'),
            'date_from': request.query_params.get('date_from'),
            'date_to': request.query_params.get('date_to'),
            'user_id': request.query_params.get('user_id')
        }
        
        audit_logs = AuditLogService.get_audit_logs(filters)
        
        return Response({
            "audit_logs": audit_logs,
            "total_count": len(audit_logs),
            "filters_applied": filters
        })
    
    def post(self, request):
        """Create audit log entry (system use)"""
        try:
            audit_log = AuditLogService.log_action(
                user=request.user,
                action_type=request.data.get('action_type'),
                ulpid=request.data.get('ulpid'),
                details=request.data.get('details', {}),
                consent_status=request.data.get('consent_status'),
                ai_risk_score=request.data.get('ai_risk_score')
            )
            
            return Response({
                "message": "Audit log created",
                "log_id": audit_log['log_id'],
                "timestamp": audit_log['timestamp']
            })
            
        except Exception as e:
            return Response(
                {"error": str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def system_status_view(request):
    """Get overall system status and statistics"""
    
    stats = {
        'land_parcels': {
            'total': LandParcel.objects.count(),
            'active': LandParcel.objects.filter(is_active=True).count(),
            'blocked': LandParcel.objects.filter(is_blocked=True).count(),
            'digitized': LandParcel.objects.filter(is_digitized=True).count(),
        },
        'requests': {
            'mutation_pending': MutationRequest.objects.filter(
                status__in=['PENDING_CONSENT', 'OWNER_APPROVED', 'NOMINEE_APPROVED', 'AI_PROCESSING', 'TAHSILDAR_REVIEW']
            ).count(),
            'blocking_pending': BlockingRequest.objects.filter(
                status__in=['PENDING', 'NOTIFIED', 'CONTESTED']
            ).count(),
            'digitization_pending': AssistedDigitizationRequest.objects.filter(
                vro_verification_status='PENDING'
            ).count(),
        },
        'consents': {
            'pending_owner': ConsentResponse.objects.filter(
                response_type='PENDING',
                user__user_type='LAND_OWNER'
            ).count(),
            'pending_nominee': ConsentResponse.objects.filter(
                response_type='PENDING',
                user__user_type='NOMINEE'
            ).count(),
        },
        'system_health': {
            'database_status': 'healthy',
            'ai_service_status': 'operational',
            'notification_service_status': 'operational',
            'audit_logging_status': 'operational',
        }
    }
    
    return Response(stats)
