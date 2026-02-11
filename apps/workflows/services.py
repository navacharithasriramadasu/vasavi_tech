"""
Service classes for Workflow operations
Handles business logic for digitization, mutations, and blocking
"""

import uuid
import json
from datetime import datetime, timedelta
from decimal import Decimal
from django.utils import timezone
from django.conf import settings
from django.db import transaction
from cryptography.fernet import Fernet

from .models import (
    AssistedDigitizationRequest, MutationRequest, RecordBlockingRequest
)
from apps.land_registry.models import LandParcel, LandOwnershipHistory
from apps.authentication.models import NomineeRelationship
from apps.alerts.utils import send_sms, send_ivr_call, initiate_ussd_session
# Temporarily comment out AI engine imports for Windows compatibility
# from apps.ai_engine.utils import assess_fraud_risk, analyze_document_for_fraud
# from apps.audit.utils import log_workflow_action


class DigitizationService:
    """Service for assisted digitization workflow"""
    
    @staticmethod
    def create_digitization_request(land_parcel, requested_by, source_documents=None):
        """Create a new digitization request"""
        with transaction.atomic():
            # Check if request already exists
            if AssistedDigitizationRequest.objects.filter(
                land_parcel=land_parcel,
                overall_status__in=['INITIATED', 'VRO_PENDING', 'TAHSILDAR_PENDING', 'FINAL_PENDING']
            ).exists():
                raise ValueError("Digitization request already exists for this land parcel")
            
            # Create request
            digitization_request = AssistedDigitizationRequest.objects.create(
                land_parcel=land_parcel,
                requested_by=requested_by,
                requester_designation=requested_by.get_full_name(),
                source_documents=source_documents or []
            )
            
            # Log creation
            log_workflow_action(
                user=requested_by,
                action='DIGITIZATION_REQUEST_CREATED',
                workflow_object=digitization_request,
                details={
                    'request_number': digitization_request.request_number,
                    'ulpid': land_parcel.ulpid
                }
            )
            
            return digitization_request
    
    @staticmethod
    def submit_for_vro_verification(digitization_request, verified_by, remarks=None):
        """Submit digitization request for VRO verification"""
        if digitization_request.vro_verification_status != 'PENDING':
            raise ValueError("Request is not pending VRO verification")
        
        digitization_request.vro_verification_status = 'SUBMITTED'
        digitization_request.save()
        
        # Log submission
        log_workflow_action(
            user=verified_by,
            action='DIGITIZATION_SUBMITTED_VRO',
            workflow_object=digitization_request,
            details={'remarks': remarks}
        )
    
    @staticmethod
    def verify_by_vro(digitization_request, verified_by, status, remarks=None):
        """Verify digitization request by VRO"""
        digitization_request.vro_verification_status = status
        digitization_request.vro_verified_by = verified_by
        digitization_request.vro_verification_date = timezone.now()
        digitization_request.vro_remarks = remarks
        
        if status == 'VERIFIED':
            # Auto-submit to Tahsildar
            digitization_request.tahsildar_verification_status = 'SUBMITTED'
        
        digitization_request.save()
        
        # Log verification
        log_workflow_action(
            user=verified_by,
            action='DIGITIZATION_VRO_VERIFIED',
            workflow_object=digitization_request,
            details={
                'status': status,
                'remarks': remarks
            }
        )
        
        return digitization_request
    
    @staticmethod
    def verify_by_tahsildar(digitization_request, verified_by, status, remarks=None):
        """Verify digitization request by Tahsildar"""
        digitization_request.tahsildar_verification_status = status
        digitization_request.tahsildar_verified_by = verified_by
        digitization_request.tahsildar_verification_date = timezone.now()
        digitization_request.tahsildar_remarks = remarks
        
        if status == 'VERIFIED':
            # Auto-submit for final approval
            digitization_request.final_approval_status = 'PENDING'
        
        digitization_request.save()
        
        # Log verification
        log_workflow_action(
            user=verified_by,
            action='DIGITIZATION_TAHSILDAR_VERIFIED',
            workflow_object=digitization_request,
            details={
                'status': status,
                'remarks': remarks
            }
        )
        
        return digitization_request
    
    @staticmethod
    def final_approval(digitization_request, approved_by, status, remarks=None):
        """Final approval of digitization request"""
        digitization_request.final_approval_status = status
        digitization_request.final_approved_by = approved_by
        digitization_request.final_approval_date = timezone.now()
        digitization_request.final_approval_remarks = remarks
        
        if status == 'APPROVED':
            digitization_request.overall_status = 'APPROVED'
            
            # Activate land parcel
            land_parcel = digitization_request.land_parcel
            land_parcel.is_digitized = True
            land_parcel.is_verified = True
            land_parcel.verification_level = 'FINAL_VERIFIED'
            land_parcel.save()
        else:
            digitization_request.overall_status = 'REJECTED'
        
        digitization_request.save()
        
        # Log final approval
        log_workflow_action(
            user=approved_by,
            action='DIGITIZATION_FINAL_APPROVAL',
            workflow_object=digitization_request,
            details={
                'status': status,
                'remarks': remarks
            }
        )
        
        return digitization_request


class MutationService:
    """Service for land mutation workflow"""
    
    @staticmethod
    def create_mutation_request(land_parcel, mutation_type, current_owner, proposed_owner, 
                             initiated_by, transaction_value=None, **kwargs):
        """Create a new mutation request"""
        with transaction.atomic():
            # Check if mutation request already exists
            if MutationRequest.objects.filter(
                land_parcel=land_parcel,
                overall_status__in=['INITIATED', 'CONSENT_PENDING', 'OFFICER_REVIEW']
            ).exists():
                raise ValueError("Mutation request already exists for this land parcel")
            
            # Create mutation request
            mutation_request = MutationRequest.objects.create(
                land_parcel=land_parcel,
                mutation_type=mutation_type,
                current_owner=current_owner,
                proposed_owner=proposed_owner,
                initiated_by=initiated_by,
                **kwargs
            )
            
            # Set financial values if provided
            if transaction_value is not None:
                mutation_request.set_transaction_value(transaction_value)
                mutation_request.save()
            
            # Perform AI risk assessment
            MutationService.perform_fraud_risk_assessment(mutation_request)
            
            # Initiate owner consent process
            MutationService.initiate_owner_consent(mutation_request)
            
            # Log creation
            log_workflow_action(
                user=initiated_by,
                action='MUTATION_REQUEST_CREATED',
                workflow_object=mutation_request,
                details={
                    'mutation_number': mutation_request.mutation_number,
                    'ulpid': land_parcel.ulpid,
                    'mutation_type': mutation_type
                }
            )
            
            return mutation_request
    
    @staticmethod
    def perform_fraud_risk_assessment(mutation_request):
        """Perform AI fraud risk assessment"""
        try:
            # Get context for risk assessment
            context = {
                'mutation_type': mutation_request.mutation_type,
                'land_parcel': mutation_request.land_parcel,
                'current_owner': mutation_request.current_owner,
                'proposed_owner': mutation_request.proposed_owner,
                'transaction_value': mutation_request.get_transaction_value(),
            }
            
            # Assess fraud risk
            risk_result = assess_fraud_risk(context)
            
            # Update mutation request with risk assessment
            mutation_request.ai_risk_score = risk_result['risk_score']
            mutation_request.ai_risk_factors = risk_result['risk_factors']
            mutation_request.ai_recommendation = risk_result['recommendation']
            mutation_request.save()
            
            # Auto-hold if high risk
            if risk_result['risk_score'] >= 80:
                mutation_request.final_approval_status = 'AUTO_HOLD'
                mutation_request.overall_status = 'ON_HOLD'
                mutation_request.save()
                
                # Escalate to vigilance
                AlertService.escalate_to_vigilance(mutation_request, risk_result)
            
        except Exception as e:
            # Log error but don't fail the mutation
            print(f"Error in fraud risk assessment: {e}")
    
    @staticmethod
    def initiate_owner_consent(mutation_request):
        """Initiate owner consent process"""
        owner = mutation_request.current_owner
        
        # Check if owner has nominees
        nominees = mutation_request.land_parcel.get_active_nominees()
        
        if nominees.exists():
            mutation_request.nominee_consent_status = 'PENDING'
        
        # Send consent request to owner
        AlertService.send_mutation_consent_request(mutation_request, owner, 'owner')
        
        # Send consent requests to nominees if required
        for nominee in nominees:
            if nominee.can_consent_mutations:
                AlertService.send_mutation_consent_request(mutation_request, nominee.nominee, 'nominee')
    
    @staticmethod
    def submit_owner_consent(mutation_request, user, consent_status, consent_method='SMS'):
        """Submit owner or nominee consent"""
        # Check if user is owner
        if mutation_request.current_owner == user:
            mutation_request.owner_consent_status = consent_status
            mutation_request.owner_consent_date = timezone.now()
            mutation_request.owner_consent_method = consent_method
            mutation_request.owner_consent_reference = str(uuid.uuid4())[:8]
        
        # Check if user is nominee
        elif mutation_request.land_parcel.get_active_nominees().filter(nominee=user).exists():
            mutation_request.nominee_consent_status = consent_status
            mutation_request.nominee_consent_date = timezone.now()
            mutation_request.nominee_consent_method = consent_method
            mutation_request.nominee_consent_reference = str(uuid.uuid4())[:8]
        
        else:
            raise ValueError("User is not authorized to submit consent for this mutation")
        
        mutation_request.save()
        
        # Log consent
        log_workflow_action(
            user=user,
            action='MUTATION_CONSENT_SUBMITTED',
            workflow_object=mutation_request,
            details={
                'consent_status': consent_status,
                'consent_method': consent_method
            }
        )
        
        # Check if all consents are received
        MutationService.check_consent_completion(mutation_request)
    
    @staticmethod
    def check_consent_completion(mutation_request):
        """Check if all required consents are received"""
        owner_consented = mutation_request.owner_consent_status == 'CONSENTED'
        
        # Check nominee consent
        nominees = mutation_request.land_parcel.get_active_nominees()
        nominee_required = nominees.filter(can_consent_mutations=True).exists()
        nominee_consented = True
        
        if nominee_required:
            nominee_consented = mutation_request.nominee_consent_status == 'CONSENTED'
        
        # If all consents received, move to officer review
        if owner_consented and nominee_consented:
            mutation_request.overall_status = 'OFFICER_REVIEW'
            mutation_request.save()
            
            # Notify officers
            AlertService.notify_officers_for_review(mutation_request)
        
        # If any consent rejected, reject mutation
        elif (mutation_request.owner_consent_status == 'REJECTED' or 
              mutation_request.nominee_consent_status == 'REJECTED'):
            mutation_request.overall_status = 'REJECTED'
            mutation_request.save()
    
    @staticmethod
    def vro_review(mutation_request, reviewed_by, status, remarks=None):
        """VRO review of mutation request"""
        mutation_request.vro_review_status = status
        mutation_request.vro_reviewed_by = reviewed_by
        mutation_request.vro_review_date = timezone.now()
        mutation_request.vro_review_remarks = remarks
        
        if status == 'REJECTED':
            mutation_request.overall_status = 'REJECTED'
        
        mutation_request.save()
        
        # Log review
        log_workflow_action(
            user=reviewed_by,
            action='MUTATION_VRO_REVIEW',
            workflow_object=mutation_request,
            details={
                'status': status,
                'remarks': remarks
            }
        )
        
        return mutation_request
    
    @staticmethod
    def tahsildar_review(mutation_request, reviewed_by, status, remarks=None):
        """Tahsildar review of mutation request"""
        mutation_request.tahsildar_review_status = status
        mutation_request.tahsildar_reviewed_by = reviewed_by
        mutation_request.tahsildar_review_date = timezone.now()
        mutation_request.tahsildar_review_remarks = remarks
        
        if status == 'REJECTED':
            mutation_request.overall_status = 'REJECTED'
        
        mutation_request.save()
        
        # Log review
        log_workflow_action(
            user=reviewed_by,
            action='MUTATION_TAHSILDAR_REVIEW',
            workflow_object=mutation_request,
            details={
                'status': status,
                'remarks': remarks
            }
        )
        
        return mutation_request
    
    @staticmethod
    def final_approval(mutation_request, approved_by, status, remarks=None):
        """Final approval of mutation request"""
        mutation_request.final_approval_status = status
        mutation_request.final_approved_by = approved_by
        mutation_request.final_approval_date = timezone.now()
        mutation_request.final_approval_remarks = remarks
        mutation_request.effective_date = timezone.now()
        
        if status == 'APPROVED':
            mutation_request.overall_status = 'APPROVED'
            
            # Execute the mutation
            MutationService.execute_mutation(mutation_request)
        else:
            mutation_request.overall_status = 'REJECTED'
        
        mutation_request.save()
        
        # Log final approval
        log_workflow_action(
            user=approved_by,
            action='MUTATION_FINAL_APPROVAL',
            workflow_object=mutation_request,
            details={
                'status': status,
                'remarks': remarks
            }
        )
        
        return mutation_request
    
    @staticmethod
    def execute_mutation(mutation_request):
        """Execute the mutation by updating land ownership"""
        with transaction.atomic():
            land_parcel = mutation_request.land_parcel
            
            # Create ownership history record
            ownership_history = LandOwnershipHistory.objects.create(
                land_parcel=land_parcel,
                previous_owner=mutation_request.current_owner,
                new_owner=mutation_request.proposed_owner,
                transaction_type=mutation_request.mutation_type,
                sale_deed_number=mutation_request.sale_deed_number,
                registration_date=mutation_request.sale_deed_date,
                initiated_by=mutation_request.initiated_by,
                approved_by=mutation_request.final_approved_by,
                approval_date=mutation_request.final_approval_date,
                status='APPROVED',
                effective_date=mutation_request.effective_date
            )
            
            # Copy financial data
            if mutation_request.enc_transaction_value:
                ownership_history.enc_transaction_value = mutation_request.enc_transaction_value
            if mutation_request.enc_stamp_duty:
                ownership_history.enc_stamp_duty = mutation_request.enc_stamp_duty
            if mutation_request.enc_registration_fee:
                ownership_history.enc_registration_fee = mutation_request.enc_registration_fee
            
            ownership_history.save()
            
            # Update land parcel ownership
            land_parcel.current_owner = mutation_request.proposed_owner
            land_parcel.last_mutation_date = mutation_request.effective_date
            land_parcel.save()
            
            return ownership_history


class BlockingService:
    """Service for record blocking workflow"""
    
    @staticmethod
    def create_blocking_request(land_parcel, blocking_type, blocking_reason, 
                              requested_by, **kwargs):
        """Create a new blocking request"""
        with transaction.atomic():
            # Create blocking request
            blocking_request = RecordBlockingRequest.objects.create(
                land_parcel=land_parcel,
                blocking_type=blocking_type,
                blocking_reason=blocking_reason,
                requested_by=requested_by,
                requester_designation=requested_by.get_full_name(),
                **kwargs
            )
            
            # Send mandatory alerts
            BlockingService.send_mandatory_alerts(blocking_request)
            
            # Log creation
            log_workflow_action(
                user=requested_by,
                action='BLOCKING_REQUEST_CREATED',
                workflow_object=blocking_request,
                details={
                    'blocking_number': blocking_request.blocking_number,
                    'ulpid': land_parcel.ulpid,
                    'blocking_reason': blocking_reason
                }
            )
            
            return blocking_request
    
    @staticmethod
    def send_mandatory_alerts(blocking_request):
        """Send mandatory owner and nominee alerts"""
        land_parcel = blocking_request.land_parcel
        owner = land_parcel.current_owner
        
        # Send owner alert
        AlertService.send_blocking_alert_to_owner(blocking_request, owner)
        
        # Send nominee alerts
        nominees = land_parcel.get_active_nominees()
        for nominee in nominees:
            AlertService.send_blocking_alert_to_nominee(blocking_request, nominee.nominee)
    
    @staticmethod
    def tahsildar_approval(blocking_request, approved_by, status, remarks=None):
        """Tahsildar approval of blocking request"""
        blocking_request.tahsildar_approval_status = status
        blocking_request.tahsildar_approved_by = approved_by
        blocking_request.tahsildar_approval_date = timezone.now()
        blocking_request.tahsildar_remarks = remarks
        
        if status == 'REJECTED':
            blocking_request.overall_status = 'REJECTED'
        
        blocking_request.save()
        
        # Log approval
        log_workflow_action(
            user=approved_by,
            action='BLOCKING_TAHSILDAR_APPROVAL',
            workflow_object=blocking_request,
            details={
                'status': status,
                'remarks': remarks
            }
        )
        
        return blocking_request
    
    @staticmethod
    def rdo_approval(blocking_request, approved_by, status, remarks=None):
        """RDO approval of blocking request"""
        blocking_request.rdo_approval_status = status
        blocking_request.rdo_approved_by = approved_by
        blocking_request.rdo_approval_date = timezone.now()
        blocking_request.rdo_remarks = remarks
        
        if status == 'REJECTED':
            blocking_request.overall_status = 'REJECTED'
        
        blocking_request.save()
        
        # Log approval
        log_workflow_action(
            user=approved_by,
            action='BLOCKING_RDO_APPROVAL',
            workflow_object=blocking_request,
            details={
                'status': status,
                'remarks': remarks
            }
        )
        
        return blocking_request
    
    @staticmethod
    def final_approval(blocking_request, approved_by, status, remarks=None):
        """Final approval and implementation of blocking request"""
        blocking_request.final_approval_status = status
        blocking_request.final_approved_by = approved_by
        blocking_request.final_approval_date = timezone.now()
        blocking_request.final_approval_remarks = remarks
        
        if status == 'APPROVED':
            blocking_request.overall_status = 'APPROVED'
            
            # Implement the block
            BlockingService.implement_block(blocking_request, approved_by)
        else:
            blocking_request.overall_status = 'REJECTED'
        
        blocking_request.save()
        
        # Log final approval
        log_workflow_action(
            user=approved_by,
            action='BLOCKING_FINAL_APPROVAL',
            workflow_object=blocking_request,
            details={
                'status': status,
                'remarks': remarks
            }
        )
        
        return blocking_request
    
    @staticmethod
    def implement_block(blocking_request, implemented_by):
        """Implement the block on the land parcel"""
        land_parcel = blocking_request.land_parcel
        
        # Block the land parcel
        land_parcel.is_blocked = True
        land_parcel.save()
        
        # Update blocking request
        blocking_request.implemented_date = timezone.now()
        blocking_request.implemented_by = implemented_by
        blocking_request.overall_status = 'IMPLEMENTED'
        blocking_request.save()
        
        # Set contest deadline (30 days from implementation)
        if blocking_request.contest_allowed:
            blocking_request.contest_deadline = blocking_request.implemented_date + timedelta(days=30)
            blocking_request.save()
        
        # Log implementation
        log_workflow_action(
            user=implemented_by,
            action='BLOCKING_IMPLEMENTED',
            workflow_object=blocking_request,
            details={
                'implementation_date': blocking_request.implemented_date,
                'contest_deadline': blocking_request.contest_deadline
            }
        )
    
    @staticmethod
    def contest_blocking(blocking_request, user, contest_details):
        """Contest a blocking request"""
        if not blocking_request.can_be_contested():
            raise ValueError("This blocking request cannot be contested")
        
        # Check if user is owner or nominee
        if blocking_request.land_parcel.current_owner != user:
            if not blocking_request.land_parcel.get_active_nominees().filter(nominee=user).exists():
                raise ValueError("User is not authorized to contest this blocking request")
        
        blocking_request.contest_submitted = True
        blocking_request.contest_details = contest_details
        blocking_request.contest_date = timezone.now()
        blocking_request.contest_status = 'PENDING'
        blocking_request.save()
        
        # Log contest
        log_workflow_action(
            user=user,
            action='BLOCKING_CONTESTED',
            workflow_object=blocking_request,
            details={'contest_details': contest_details}
        )
        
        # Notify officials
        AlertService.notify_officers_for_contest(blocking_request)
        
        return blocking_request
    
    @staticmethod
    def lift_block(blocking_request, lifted_by, reason=None):
        """Lift a block on land parcel"""
        land_parcel = blocking_request.land_parcel
        
        # Unblock the land parcel
        land_parcel.is_blocked = False
        land_parcel.save()
        
        # Update blocking request
        blocking_request.overall_status = 'LIFTED'
        blocking_request.save()
        
        # Log lifting
        log_workflow_action(
            user=lifted_by,
            action='BLOCKING_LIFTED',
            workflow_object=blocking_request,
            details={'reason': reason}
        )


class AlertService:
    """Service for sending alerts and notifications"""
    
    @staticmethod
    def send_digitization_alert(digitization_request, action):
        """Send digitization alerts"""
        land_parcel = digitization_request.land_parcel
        owner = land_parcel.current_owner
        
        if action == 'verify':
            message = f"Your land record digitization request {digitization_request.request_number} for ULPID {land_parcel.ulpid} has been verified."
        elif action == 'reject':
            message = f"Your land record digitization request {digitization_request.request_number} for ULPID {land_parcel.ulpid} has been rejected."
        else:
            return
        
        # Send SMS to owner
        send_sms(owner.mobile_number, message)
    
    @staticmethod
    def send_mutation_consent_request(mutation_request, user, user_type):
        """Send mutation consent request via SMS/IVR/USSD"""
        land_parcel = mutation_request.land_parcel
        
        if user.profile.is_feature_phone_user:
            # Use IVR for feature phone users
            ivr_message = f"This is ILRS calling about a mutation request for your land {land_parcel.ulpid}. Press 1 to consent, 2 to reject, 3 to call back."
            send_ivr_call(user.mobile_number, 'mutation_consent', {
                'mutation_number': mutation_request.mutation_number,
                'ulpid': land_parcel.ulpid,
                'user_type': user_type
            })
        else:
            # Use SMS for smartphone users
            consent_url = f"https://ilrs.gov.in/consent/{mutation_request.mutation_number}"
            message = f"Mutation request for your land {land_parcel.ulpid}. Consent required. Visit {consent_url} or reply CONSENT/REJECT to this message."
            send_sms(user.mobile_number, message)
    
    @staticmethod
    def send_mutation_alert(mutation_request, action):
        """Send mutation alerts"""
        land_parcel = mutation_request.land_parcel
        
        if action == 'approve':
            # Notify current owner
            message = f"Mutation request for your land {land_parcel.ulpid} has been approved. Ownership transfer will be effective from {mutation_request.effective_date}."
            send_sms(mutation_request.current_owner.mobile_number, message)
            
            # Notify new owner
            message = f"Mutation request for land {land_parcel.ulpid} has been approved. You are now the registered owner."
            send_sms(mutation_request.proposed_owner.mobile_number, message)
        
        elif action == 'reject':
            message = f"Mutation request for your land {land_parcel.ulpid} has been rejected."
            send_sms(mutation_request.current_owner.mobile_number, message)
    
    @staticmethod
    def send_blocking_alert_to_owner(blocking_request, owner):
        """Send blocking alert to land owner"""
        land_parcel = blocking_request.land_parcel
        
        if owner.profile.is_feature_phone_user:
            # Use IVR for feature phone users
            ivr_message = f"This is ILRS calling about an important notice regarding your land {land_parcel.ulpid}. A blocking request has been filed. Press 1 to hear details."
            send_ivr_call(owner.mobile_number, 'blocking_notice', {
                'blocking_number': blocking_request.blocking_number,
                'ulpid': land_parcel.ulpid,
                'blocking_reason': blocking_request.blocking_reason
            })
        else:
            # Use SMS for smartphone users
            message = f"IMPORTANT: A blocking request has been filed for your land {land_parcel.ulpid}. Reason: {blocking_request.blocking_reason}. Contact your nearest revenue office immediately."
            send_sms(owner.mobile_number, message)
        
        blocking_request.owner_alert_sent = True
        blocking_request.owner_alert_date = timezone.now()
        blocking_request.save()
    
    @staticmethod
    def send_blocking_alert_to_nominee(blocking_request, nominee):
        """Send blocking alert to nominee"""
        land_parcel = blocking_request.land_parcel
        
        if nominee.profile.is_feature_phone_user:
            # Use IVR for feature phone users
            ivr_message = f"This is ILRS calling about land {land_parcel.ulpid} for which you are a nominee. A blocking request has been filed."
            send_ivr_call(nominee.mobile_number, 'blocking_notice_nominee', {
                'blocking_number': blocking_request.blocking_number,
                'ulpid': land_parcel.ulpid
            })
        else:
            # Use SMS for smartphone users
            message = f"Notice: A blocking request has been filed for land {land_parcel.ulpid} where you are a nominated person."
            send_sms(nominee.mobile_number, message)
        
        blocking_request.nominee_alert_sent = True
        blocking_request.nominee_alert_date = timezone.now()
        blocking_request.save()
    
    @staticmethod
    def send_blocking_alert(blocking_request, action):
        """Send blocking alerts"""
        land_parcel = blocking_request.land_parcel
        owner = land_parcel.current_owner
        
        if action == 'approve':
            message = f"Blocking request for your land {land_parcel.ulpid} has been approved and implemented. Your land records are now blocked."
            send_sms(owner.mobile_number, message)
        
        elif action == 'reject':
            message = f"Blocking request for your land {land_parcel.ulpid} has been rejected."
            send_sms(owner.mobile_number, message)
    
    @staticmethod
    def escalate_to_vigilance(mutation_request, risk_result):
        """Escalate high-risk mutations to vigilance"""
        # In production, this would send alerts to vigilance officers
        message = f"HIGH RISK ALERT: Mutation {mutation_request.mutation_number} for land {mutation_request.land_parcel.ulpid} requires immediate attention. Risk Score: {risk_result['risk_score']}"
        
        # Send to vigilance officers (mock implementation)
        vigilance_officers = User.objects.filter(user_type='VIGILANCE', is_active=True)
        for officer in vigilance_officers:
            send_sms(officer.mobile_number, message)
    
    @staticmethod
    def notify_officers_for_review(mutation_request):
        """Notify officers for mutation review"""
        # Notify VROs and Tahsildars in the jurisdiction
        land_parcel = mutation_request.land_parcel
        jurisdiction_data = land_parcel.get_jurisdiction_data()
        
        # Get officers in jurisdiction
        vros = User.objects.filter(
            user_type='VRO',
            jurisdiction_code=jurisdiction_data.get('village_code'),
            is_active=True
        )
        
        tahsildars = User.objects.filter(
            user_type='TAHSILDAR',
            jurisdiction_code=jurisdiction_data.get('taluk_code'),
            is_active=True
        )
        
        message = f"Mutation {mutation_request.mutation_number} for land {land_parcel.ulpid} is ready for officer review."
        
        for officer in list(vros) + list(tahsildars):
            send_sms(officer.mobile_number, message)
    
    @staticmethod
    def notify_officers_for_contest(blocking_request):
        """Notify officers about blocking contest"""
        land_parcel = blocking_request.land_parcel
        jurisdiction_data = land_parcel.get_jurisdiction_data()
        
        # Get officers in jurisdiction
        tahsildars = User.objects.filter(
            user_type='TAHSILDAR',
            jurisdiction_code=jurisdiction_data.get('taluk_code'),
            is_active=True
        )
        
        rdos = User.objects.filter(
            user_type='RDO',
            jurisdiction_code=jurisdiction_data.get('revenue_division_code'),
            is_active=True
        )
        
        message = f"Blocking request {blocking_request.blocking_number} for land {land_parcel.ulpid} has been contested. Review required."
        
        for officer in list(tahsildars) + list(rdos):
            send_sms(officer.mobile_number, message)


class WorkflowService:
    """Service for workflow statistics and management"""
    
    @staticmethod
    def get_digitization_stats(user):
        """Get digitization statistics for user's jurisdiction"""
        queryset = AssistedDigitizationRequest.objects.all()
        
        # Apply jurisdiction filter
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
        
        return {
            'total': queryset.count(),
            'pending': queryset.filter(overall_status__in=['INITIATED', 'VRO_PENDING', 'TAHSILDAR_PENDING', 'FINAL_PENDING']).count(),
            'approved': queryset.filter(overall_status='APPROVED').count(),
            'rejected': queryset.filter(overall_status='REJECTED').count(),
            'vro_pending': queryset.filter(vro_verification_status='PENDING').count(),
            'tahsildar_pending': queryset.filter(tahsildar_verification_status='PENDING').count(),
        }
    
    @staticmethod
    def get_mutation_stats(user):
        """Get mutation statistics for user's jurisdiction"""
        queryset = MutationRequest.objects.all()
        
        # Apply jurisdiction filter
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
        
        return {
            'total': queryset.count(),
            'consent_pending': queryset.filter(overall_status='CONSENT_PENDING').count(),
            'officer_review': queryset.filter(overall_status='OFFICER_REVIEW').count(),
            'approved': queryset.filter(overall_status='APPROVED').count(),
            'rejected': queryset.filter(overall_status='REJECTED').count(),
            'high_risk': queryset.filter(ai_risk_score__gte=70).count(),
        }
    
    @staticmethod
    def get_blocking_stats(user):
        """Get blocking statistics for user's jurisdiction"""
        queryset = RecordBlockingRequest.objects.all()
        
        # Apply jurisdiction filter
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
        
        return {
            'total': queryset.count(),
            'alerts_pending': queryset.filter(overall_status='ALERTS_PENDING').count(),
            'approval_pending': queryset.filter(overall_status='APPROVAL_PENDING').count(),
            'implemented': queryset.filter(overall_status='IMPLEMENTED').count(),
            'rejected': queryset.filter(overall_status='REJECTED').count(),
            'contested': queryset.filter(contest_submitted=True).count(),
        }
