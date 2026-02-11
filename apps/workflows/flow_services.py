"""
ILRS Core Flow Services
Implements all critical services for consent, alerts, AI analysis, document verification, and audit logging
"""

import uuid
import json
import hashlib
from datetime import datetime, timedelta
from decimal import Decimal
from django.utils import timezone
from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction

from .models import (
    MutationRequest, AssistedDigitizationRequest
)
from apps.authentication.models import User, NomineeRelationship
from apps.land_registry.models import LandParcel


class AlertService:
    """
    Service for sending alerts via SMS, IVR, USSD, Email
    Ensures all stakeholders are notified for every action
    """
    
    @staticmethod
    def send_land_activation_alert(land_parcel, initiated_by):
        """Send activation alert to land owner"""
        try:
            message = f"""
ILRS: Your land record {land_parcel.ulpid} has been digitally activated.
Village: {land_parcel.survey_number.village.name}
Area: {land_parcel.area} sq.m
Activated by: {initiated_by.get_full_name()}
Date: {timezone.now().strftime('%Y-%m-%d %H:%M')}
"""
            
            # Send SMS
            AlertService._send_sms(
                mobile_number=land_parcel.current_owner.mobile_number,
                message=message.strip()
            )
            
            # Send IVR call for feature phone users
            if land_parcel.current_owner.is_feature_phone_user:
                AlertService._send_ivr_call(
                    mobile_number=land_parcel.current_owner.mobile_number,
                    message=f"Your land record {land_parcel.ulpid} has been activated. Press 1 to confirm."
                )
            
            return True
            
        except Exception as e:
            print(f"Error sending land activation alert: {e}")
            return False
    
    @staticmethod
    def send_mutation_completion_alert(mutation_request):
        """Send mutation completion alerts"""
        try:
            # Alert to new owner
            owner_message = f"""
ILRS: Land mutation completed successfully.
ULPID: {mutation_request.ulpid}
You are now the registered owner.
Request: {mutation_request.request_number}
Date: {timezone.now().strftime('%Y-%m-%d %H:%M')}
"""
            
            AlertService._send_sms(
                mobile_number=mutation_request.proposed_owner.mobile_number,
                message=owner_message.strip()
            )
            
            # Alert to previous owner
            previous_owner_message = f"""
ILRS: Your land mutation has been completed.
ULPID: {mutation_request.ulpid}
Ownership transferred to: {mutation_request.proposed_owner.get_full_name()}
Request: {mutation_request.request_number}
Date: {timezone.now().strftime('%Y-%m-%d %H:%M')}
"""
            
            AlertService._send_sms(
                mobile_number=mutation_request.current_owner.mobile_number,
                message=previous_owner_message.strip()
            )
            
            return True
            
        except Exception as e:
            print(f"Error sending mutation completion alert: {e}")
            return False
    
    @staticmethod
    def send_blocking_notification(blocking_request):
        """Send blocking notification to owner and nominees"""
        try:
            results = {
                'owner_notified': False,
                'nominee_notified': False,
                'alerts_sent': []
            }
            
            # Owner notification
            owner_message = f"""
ILRS: IMPORTANT - Your land record is being blocked.
ULPID: {blocking_request.ulpid}
Reason: {blocking_request.blocking_reason}
Legal Reference: {blocking_request.legal_reference}
Initiated by: {blocking_request.initiated_by.get_full_name()}
Response Deadline: {blocking_request.response_timeout.strftime('%Y-%m-%d %H:%M')}

Reply CONTEST to contest or ACK to acknowledge.
"""
            
            if AlertService._send_sms(
                mobile_number=blocking_request.land_parcel.current_owner.mobile_number,
                message=owner_message.strip()
            ):
                results['owner_notified'] = True
                results['alerts_sent'].append({
                    'type': 'SMS_OWNER',
                    'mobile': blocking_request.land_parcel.current_owner.mobile_number,
                    'timestamp': timezone.now()
                })
            
            # Nominee notification
            nominee_relationships = NomineeRelationship.objects.filter(
                land_owner=blocking_request.land_parcel.current_owner,
                is_active=True,
                is_verified=True
            )
            
            for nominee_rel in nominee_relationships:
                nominee_message = f"""
ILRS: IMPORTANT - Land record nominated to you is being blocked.
ULPID: {blocking_request.ulpid}
Owner: {blocking_request.land_parcel.current_owner.get_full_name()}
Reason: {blocking_request.blocking_reason}
Response Deadline: {blocking_request.response_timeout.strftime('%Y-%m-%d %H:%M')}

Reply CONTEST to contest or ACK to acknowledge.
"""
                
                if AlertService._send_sms(
                    mobile_number=nominee_rel.nominee.mobile_number,
                    message=nominee_message.strip()
                ):
                    results['nominee_notified'] = True
                    results['alerts_sent'].append({
                        'type': 'SMS_NOMINEE',
                        'mobile': nominee_rel.nominee.mobile_number,
                        'timestamp': timezone.now()
                    })
            
            return results
            
        except Exception as e:
            print(f"Error sending blocking notification: {e}")
            return {'owner_notified': False, 'nominee_notified': False, 'alerts_sent': []}
    
    @staticmethod
    def escalate_to_rdo(blocking_request):
        """Escalate contested blocking to RDO"""
        try:
            rdo_users = User.objects.filter(
                user_type='RDO',
                is_active=True
            )
            
            for rdo in rdo_users:
                message = f"""
ILRS ALERT: Blocking request contested - RDO intervention required.
Request: {blocking_request.request_number}
ULPID: {blocking_request.ulpid}
Owner Contestation: {blocking_request.owner_contestation_reason}
Please review in admin panel.
"""
                
                AlertService._send_sms(
                    mobile_number=rdo.mobile_number,
                    message=message.strip()
                )
            
            return True
            
        except Exception as e:
            print(f"Error escalating to RDO: {e}")
            return False
    
    @staticmethod
    def _send_sms(mobile_number, message):
        """Send SMS (integrate with SMS gateway)"""
        try:
            # TODO: Integrate with actual SMS gateway
            # For now, just log the message
            print(f"SMS to {mobile_number}: {message}")
            return True
        except Exception as e:
            print(f"Error sending SMS: {e}")
            return False
    
    @staticmethod
    def _send_ivr_call(mobile_number, message):
        """Send IVR call (integrate with IVR system)"""
        try:
            # TODO: Integrate with actual IVR system
            # For now, just log the call
            print(f"IVR Call to {mobile_number}: {message}")
            return True
        except Exception as e:
            print(f"Error making IVR call: {e}")
            return False


class ConsentService:
    """
    Service for managing consent collection and verification
    Ensures proper consent is obtained before any land record changes
    """
    
    @staticmethod
    def initiate_consent_process(request_type, request_id, ulpid, owner, nominee_relationships):
        """Initiate consent process for owner and nominees"""
        try:
            results = {
                'owner_status': 'PENDING',
                'nominee_status': 'NOT_APPLICABLE',
                'alerts_sent': []
            }
            
            # Generate consent codes
            owner_consent_code = ConsentService._generate_consent_code()
            
            # Send owner consent request
            owner_message = f"""
ILRS: Mutation request for your land {ulpid}.
Request ID: {request_id}
Press 1 to APPROVE, 2 to REJECT
Consent Code: {owner_consent_code}
Reply within 72 hours.
"""
            
            if AlertService._send_sms(
                mobile_number=owner.mobile_number,
                message=owner_message.strip()
            ):
                results['alerts_sent'].append({
                    'type': 'SMS_OWNER_CONSENT',
                    'mobile': owner.mobile_number,
                    'consent_code': owner_consent_code,
                    'timestamp': timezone.now()
                })
            
            # Send nominee consent requests if applicable
            if nominee_relationships.exists():
                results['nominee_status'] = 'PENDING'
                
                for nominee_rel in nominee_relationships:
                    nominee_consent_code = ConsentService._generate_consent_code()
                    
                    nominee_message = f"""
ILRS: Mutation request for land nominated to you {ulpid}.
Request ID: {request_id}
Press 1 to APPROVE, 2 to REJECT
Consent Code: {nominee_consent_code}
Reply within 72 hours.
"""
                    
                    if AlertService._send_sms(
                        mobile_number=nominee_rel.nominee.mobile_number,
                        message=nominee_message.strip()
                    ):
                        results['alerts_sent'].append({
                            'type': 'SMS_NOMINEE_CONSENT',
                            'mobile': nominee_rel.nominee.mobile_number,
                            'consent_code': nominee_consent_code,
                            'timestamp': timezone.now()
                        })
            
            return results
            
        except Exception as e:
            print(f"Error initiating consent process: {e}")
            return {'owner_status': 'ERROR', 'nominee_status': 'ERROR', 'alerts_sent': []}
    
    @staticmethod
    def verify_and_record_consent(request_type, request_id, user, consent_status, consent_method, verification_code, request_data):
        """Verify and record consent"""
        try:
            with transaction.atomic():
                # Determine user role
                user_role = ConsentService._determine_user_role(request_type, request_id, user)
                
                # Create consent record
                consent_record = ConsentRecord.objects.create(
                    request_type=request_type,
                    request_id=request_id,
                    request_number=request_data.get('request_number', ''),
                    ulpid=request_data.get('ulpid', ''),
                    consenting_user=user,
                    user_role=user_role,
                    consent_status=consent_status,
                    consent_method=consent_method,
                    mobile_number=user.mobile_number,
                    consent_message=request_data.get('consent_message', ''),
                    consent_response=request_data.get('consent_response', ''),
                    verification_code=verification_code,
                    ip_address=request_data.get('ip_address'),
                    user_agent=request_data.get('user_agent'),
                    consent_location=request_data.get('location', {})
                )
                
                return {
                    'verified': True,
                    'consent_id': consent_record.id,
                    'user_role': user_role
                }
                
        except Exception as e:
            print(f"Error verifying consent: {e}")
            return {'verified': False, 'error': str(e)}
    
    @staticmethod
    def get_pending_consent_requests(user):
        """Get pending consent requests for a user"""
        try:
            pending_requests = []
            
            # Check mutation requests
            mutation_requests = MutationRequest.objects.filter(
                current_owner=user,
                owner_consent_status='PENDING'
            )
            
            for req in mutation_requests:
                pending_requests.append({
                    'request_type': 'MUTATION',
                    'request_id': str(req.id),
                    'request_number': req.request_number,
                    'ulpid': req.ulpid,
                    'role': 'OWNER',
                    'deadline': req.consent_timeout,
                    'mutation_type': req.mutation_type
                })
            
            # Check nominee requests
            nominee_relationships = NomineeRelationship.objects.filter(
                nominee=user,
                is_active=True,
                is_verified=True
            )
            
            for nominee_rel in nominee_relationships:
                mutation_requests = MutationRequest.objects.filter(
                    current_owner=nominee_rel.land_owner,
                    nominee_consent_status='PENDING'
                )
                
                for req in mutation_requests:
                    pending_requests.append({
                        'request_type': 'MUTATION',
                        'request_id': str(req.id),
                        'request_number': req.request_number,
                        'ulpid': req.ulpid,
                        'role': 'NOMINEE',
                        'deadline': req.consent_timeout,
                        'mutation_type': req.mutation_type
                    })
            
            return pending_requests
            
        except Exception as e:
            print(f"Error getting pending consent requests: {e}")
            return []
    
    @staticmethod
    def _generate_consent_code():
        """Generate unique consent code"""
        return str(uuid.uuid4())[:8].upper()
    
    @staticmethod
    def _determine_user_role(request_type, request_id, user):
        """Determine user's role in the request"""
        if request_type == 'MUTATION':
            try:
                mutation_request = MutationRequest.objects.get(id=request_id)
                if mutation_request.current_owner == user:
                    return 'OWNER'
                else:
                    return 'NOMINEE'
            except MutationRequest.DoesNotExist:
                return 'UNKNOWN'
        
        return 'UNKNOWN'


class AIRiskService:
    """
    AI Risk Analysis Service (Advisory Only)
    Analyzes fraud risk and provides recommendations
    """
    
    @staticmethod
    def analyze_mutation_risk(mutation_request):
        """Analyze risk for mutation request"""
        try:
            risk_factors = []
            risk_score = Decimal('0.0000')
            
            # Factor 1: Mutation frequency
            frequency_score = AIRiskService._analyze_mutation_frequency(mutation_request)
            risk_factors.append(frequency_score)
            risk_score += Decimal(str(frequency_score['score']))
            
            # Factor 2: Officer activity pattern
            officer_score = AIRiskService._analyze_officer_activity(mutation_request.initiated_by)
            risk_factors.append(officer_score)
            risk_score += Decimal(str(officer_score['score']))
            
            # Factor 3: Owner activity pattern
            owner_score = AIRiskService._analyze_owner_activity(mutation_request.current_owner)
            risk_factors.append(owner_score)
            risk_score += Decimal(str(owner_score['score']))
            
            # Factor 4: Document similarity
            doc_score = AIRiskService._analyze_document_similarity(mutation_request)
            risk_factors.append(doc_score)
            risk_score += Decimal(str(doc_score['score']))
            
            # Normalize risk score to 0-1
            risk_score = min(risk_score, Decimal('1.0000'))
            
            # Determine risk level
            if risk_score >= Decimal('0.7000'):
                risk_level = 'HIGH'
            elif risk_score >= Decimal('0.4000'):
                risk_level = 'MEDIUM'
            else:
                risk_level = 'LOW'
            
            # Generate recommendations
            recommendations = AIRiskService._generate_recommendations(risk_level, risk_factors)
            
            return {
                'risk_score': risk_score,
                'risk_level': risk_level,
                'risk_factors': risk_factors,
                'recommendations': recommendations
            }
            
        except Exception as e:
            print(f"Error analyzing mutation risk: {e}")
            return {
                'risk_score': Decimal('0.5000'),
                'risk_level': 'MEDIUM',
                'risk_factors': [{'factor': 'Analysis Error', 'score': 0.5, 'details': str(e)}],
                'recommendations': ['Manual review recommended due to analysis error']
            }
    
    @staticmethod
    def analyze_request_risk(request_type, request_id, analysis_context):
        """Generic risk analysis for any request"""
        try:
            # For now, return a basic risk analysis
            # TODO: Implement comprehensive risk analysis
            
            base_score = Decimal('0.3000')
            
            # Add context-based adjustments
            if analysis_context.get('high_value_transaction'):
                base_score += Decimal('0.2000')
            
            if analysis_context.get('first_time_user'):
                base_score += Decimal('0.1000')
            
            if analysis_context.get('suspicious_pattern'):
                base_score += Decimal('0.3000')
            
            risk_score = min(base_score, Decimal('1.0000'))
            
            if risk_score >= Decimal('0.7000'):
                risk_level = 'HIGH'
            elif risk_score >= Decimal('0.4000'):
                risk_level = 'MEDIUM'
            else:
                risk_level = 'LOW'
            
            return {
                'risk_score': risk_score,
                'risk_level': risk_level,
                'risk_factors': [
                    {
                        'factor': 'Context Analysis',
                        'score': float(risk_score),
                        'details': 'Based on provided context'
                    }
                ],
                'recommendations': [
                    'Review all documents carefully',
                    'Verify identities of all parties',
                    'Consider additional verification if high risk'
                ]
            }
            
        except Exception as e:
            print(f"Error analyzing request risk: {e}")
            return {
                'risk_score': Decimal('0.5000'),
                'risk_level': 'MEDIUM',
                'risk_factors': [{'factor': 'Analysis Error', 'score': 0.5, 'details': str(e)}],
                'recommendations': ['Manual review recommended due to analysis error']
            }
    
    @staticmethod
    def _analyze_mutation_frequency(mutation_request):
        """Analyze mutation frequency for the land parcel"""
        try:
            # Count mutations in last 2 years
            two_years_ago = timezone.now() - timedelta(days=730)
            recent_mutations = MutationRequest.objects.filter(
                land_parcel=mutation_request.land_parcel,
                created_at__gte=two_years_ago,
                overall_status='APPROVED'
            ).count()
            
            if recent_mutations == 0:
                return {'factor': 'Mutation Frequency', 'score': 0.0, 'details': 'No recent mutations'}
            elif recent_mutations == 1:
                return {'factor': 'Mutation Frequency', 'score': 0.1, 'details': 'One mutation in 2 years'}
            elif recent_mutations == 2:
                return {'factor': 'Mutation Frequency', 'score': 0.2, 'details': 'Two mutations in 2 years'}
            else:
                return {'factor': 'Mutation Frequency', 'score': 0.4, 'details': f'{recent_mutations} mutations in 2 years'}
                
        except Exception as e:
            return {'factor': 'Mutation Frequency', 'score': 0.2, 'details': f'Analysis error: {e}'}
    
    @staticmethod
    def _analyze_officer_activity(officer):
        """Analyze officer's activity pattern"""
        try:
            # Count requests initiated in last 30 days
            thirty_days_ago = timezone.now() - timedelta(days=30)
            recent_requests = MutationRequest.objects.filter(
                initiated_by=officer,
                created_at__gte=thirty_days_ago
            ).count()
            
            if recent_requests <= 5:
                return {'factor': 'Officer Activity', 'score': 0.0, 'details': 'Normal activity level'}
            elif recent_requests <= 10:
                return {'factor': 'Officer Activity', 'score': 0.1, 'details': 'Moderate activity level'}
            else:
                return {'factor': 'Officer Activity', 'score': 0.2, 'details': f'High activity: {recent_requests} requests in 30 days'}
                
        except Exception as e:
            return {'factor': 'Officer Activity', 'score': 0.1, 'details': f'Analysis error: {e}'}
    
    @staticmethod
    def _analyze_owner_activity(owner):
        """Analyze owner's activity pattern"""
        try:
            # Count mutations involving owner in last 2 years
            two_years_ago = timezone.now() - timedelta(days=730)
            owner_mutations = MutationRequest.objects.filter(
                models.Q(current_owner=owner) | models.Q(proposed_owner=owner),
                created_at__gte=two_years_ago,
                overall_status='APPROVED'
            ).count()
            
            if owner_mutations == 0:
                return {'factor': 'Owner Activity', 'score': 0.0, 'details': 'No recent activity'}
            elif owner_mutations <= 2:
                return {'factor': 'Owner Activity', 'score': 0.05, 'details': 'Normal activity level'}
            else:
                return {'factor': 'Owner Activity', 'score': 0.15, 'details': f'High activity: {owner_mutations} mutations in 2 years'}
                
        except Exception as e:
            return {'factor': 'Owner Activity', 'score': 0.05, 'details': f'Analysis error: {e}'}
    
    @staticmethod
    def _analyze_document_similarity(mutation_request):
        """Analyze document similarity and patterns"""
        try:
            # TODO: Implement document similarity analysis
            # For now, return a basic score
            return {'factor': 'Document Similarity', 'score': 0.1, 'details': 'Document analysis pending'}
                
        except Exception as e:
            return {'factor': 'Document Similarity', 'score': 0.1, 'details': f'Analysis error: {e}'}
    
    @staticmethod
    def _generate_recommendations(risk_level, risk_factors):
        """Generate recommendations based on risk level"""
        recommendations = []
        
        if risk_level == 'HIGH':
            recommendations.extend([
                'Senior officer review mandatory',
                'Additional document verification required',
                'Consider site verification',
                'Enhanced identity verification for all parties'
            ])
        elif risk_level == 'MEDIUM':
            recommendations.extend([
                'Standard review process',
                'Verify all documents carefully',
                'Consider additional verification if needed'
            ])
        else:
            recommendations.extend([
                'Standard processing',
                'Basic verification sufficient'
            ])
        
        # Add specific recommendations based on risk factors
        for factor in risk_factors:
            if factor['score'] > 0.3:
                recommendations.append(f"Review: {factor['factor']}")
        
        return recommendations


class DocumentVerificationService:
    """
    Document Verification Service
    Detects fake documents and anomalies
    """
    
    @staticmethod
    def verify_document(document_id, document_type, analysis_options):
        """Verify document authenticity"""
        try:
            # TODO: Implement actual document verification
            # For now, return a mock verification
            
            authenticity_score = Decimal('0.8500')
            fake_probability = Decimal('0.1500')
            
            anomalies = [
                {
                    'type': 'Font Inconsistency',
                    'severity': 'LOW',
                    'description': 'Minor font variation detected'
                },
                {
                    'type': 'Stamp Quality',
                    'severity': 'MEDIUM',
                    'description': 'Stamp appears slightly faded'
                }
            ]
            
            verification_status = 'VERIFIED'
            requires_senior_review = fake_probability > Decimal('0.3000')
            
            if requires_senior_review:
                verification_status = 'REQUIRES_REVIEW'
            
            return {
                'authenticity_score': authenticity_score,
                'fake_probability': fake_probability,
                'verification_status': verification_status,
                'anomalies': anomalies,
                'requires_senior_review': requires_senior_review,
                'analysis_details': {
                    'ocr_confidence': 0.92,
                    'pattern_match': 0.88,
                    'signature_verification': 0.79
                }
            }
            
        except Exception as e:
            print(f"Error verifying document: {e}")
            return {
                'authenticity_score': Decimal('0.5000'),
                'fake_probability': Decimal('0.5000'),
                'verification_status': 'ERROR',
                'anomalies': [{'type': 'System Error', 'severity': 'HIGH', 'description': str(e)}],
                'requires_senior_review': True
            }


class AuditLogService:
    """
    Immutable Audit Logging Service
    Stores all actions in append-only log for vigilance
    """
    
    @staticmethod
    def log_action(user, action_type, ulpid, details=None, consent_status=None, ai_risk_score=None):
        """Log action to immutable audit trail"""
        try:
            # Create audit log entry
            audit_entry = {
                'log_id': str(uuid.uuid4()),
                'timestamp': timezone.now().isoformat(),
                'user_id': str(user.id),
                'user_role': user.user_type,
                'user_name': user.get_full_name(),
                'action_type': action_type,
                'ulpid': ulpid,
                'details': details or {},
                'consent_status': consent_status,
                'ai_risk_score': float(ai_risk_score) if ai_risk_score else None,
                'ip_address': getattr(user, 'last_login_ip', None),
                'session_id': getattr(user, 'session_key', None),
                'checksum': None  # Will be calculated
            }
            
            # Calculate checksum for integrity
            audit_entry['checksum'] = AuditLogService._calculate_checksum(audit_entry)
            
            # TODO: Store in MongoDB or append-only file system
            # For now, just print the log entry
            print(f"AUDIT LOG: {json.dumps(audit_entry, indent=2)}")
            
            return {
                'log_id': audit_entry['log_id'],
                'timestamp': audit_entry['timestamp']
            }
            
        except Exception as e:
            print(f"Error logging action: {e}")
            return None
    
    @staticmethod
    def get_audit_logs(filters):
        """Get audit logs with filters (Vigilance only)"""
        try:
            # TODO: Implement actual audit log retrieval from MongoDB
            # For now, return mock data
            
            mock_logs = [
                {
                    'log_id': str(uuid.uuid4()),
                    'timestamp': timezone.now().isoformat(),
                    'user_name': 'Test User',
                    'user_role': 'VRO',
                    'action_type': 'MUTATION_INITIATED',
                    'ulpid': 'AP-01-01-01-0001-123-1-A1B2C3D4',
                    'details': {'request_id': str(uuid.uuid4())},
                    'risk_score': 0.25
                }
            ]
            
            # Apply filters
            if filters.get('ulpid'):
                mock_logs = [log for log in mock_logs if log.get('ulpid') == filters['ulpid']]
            
            if filters.get('action_type'):
                mock_logs = [log for log in mock_logs if log.get('action_type') == filters['action_type']]
            
            return mock_logs
            
        except Exception as e:
            print(f"Error getting audit logs: {e}")
            return []
    
    @staticmethod
    def _calculate_checksum(audit_entry):
        """Calculate checksum for audit entry integrity"""
        try:
            # Create string representation of entry without checksum
            entry_str = json.dumps({
                k: v for k, v in audit_entry.items() 
                if k != 'checksum'
            }, sort_keys=True)
            
            # Calculate SHA-256 hash
            return hashlib.sha256(entry_str.encode()).hexdigest()
            
        except Exception as e:
            print(f"Error calculating checksum: {e}")
            return None
