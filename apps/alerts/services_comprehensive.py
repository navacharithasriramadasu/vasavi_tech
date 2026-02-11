"""
Comprehensive Alert Services for ILRS - All Functions with SMS
"""

import os
import django
from django.utils import timezone
from datetime import datetime
from .utils import send_sms

class ComprehensiveAlertService:
    """Comprehensive alert service for all ILRS functions"""
    
    @staticmethod
    def send_otp_registration(mobile_number, otp, user_type="Owner"):
        """Send OTP during registration"""
        try:
            message = f"""Your ILRS OTP is {otp}
Do not share with anyone.
- ILRS Registration"""
            
            result = send_sms(mobile_number, message)
            
            print(f"OTP SMS sent to {user_type} ({mobile_number}): {otp}")
            
            return result
            
        except Exception as e:
            print(f"OTP SMS ERROR: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def send_record_access_alert(land_parcel, officer_name, officer_id):
        """Send alert when VRO accesses land record"""
        try:
            # Get owner and nominee details
            owner_mobile = land_parcel.current_owner.mobile_number
            ulpid = land_parcel.ulpid
            
            # Send to Owner
            owner_message = f"""Your land record (ULPID {ulpid}) was accessed by {officer_name} ({officer_id}).
This is for official processing only.
- ILRS System"""
            
            owner_result = send_sms(owner_mobile, owner_message)
            
            # Send to Nominee (if exists)
            nominee_result = {'success': True, 'message_id': 'no_nominee'}
            try:
                nominee = land_parcel.nominee_relationship.first().nominee
                nominee_message = f"""Land record {ulpid} accessed by {officer_name} ({officer_id}).
- ILRS System"""
                nominee_result = send_sms(nominee.mobile_number, nominee_message)
            except:
                print("No nominee found for this land parcel")
            
            print(f"Record access alerts sent for ULPID {ulpid}")
            
            return {
                'owner_result': owner_result,
                'nominee_result': nominee_result,
                'ulpid': ulpid,
                'officer': officer_name
            }
            
        except Exception as e:
            print(f"Record access alert ERROR: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def send_digitization_alert(land_parcel, officer_name, officer_id):
        """Send alert for land record digitization"""
        try:
            owner_mobile = land_parcel.current_owner.mobile_number
            ulpid = land_parcel.ulpid
            
            # Send to Owner
            owner_message = f"""Your land record is being digitized by {officer_name} ({officer_id}).
No ownership change. For info only.
ULPID: {ulpid}
- ILRS System"""
            
            owner_result = send_sms(owner_mobile, owner_message)
            
            # Send to Nominee (if exists)
            nominee_result = {'success': True, 'message_id': 'no_nominee'}
            try:
                nominee = land_parcel.nominee_relationship.first().nominee
                nominee_message = f"""Land record {ulpid} is being digitized by {officer_name} ({officer_id}).
No ownership change. For info only.
- ILRS System"""
                nominee_result = send_sms(nominee.mobile_number, nominee_message)
            except:
                print("No nominee found for this land parcel")
            
            print(f"Digitization alerts sent for ULPID {ulpid}")
            
            return {
                'owner_result': owner_result,
                'nominee_result': nominee_result,
                'ulpid': ulpid,
                'officer': officer_name
            }
            
        except Exception as e:
            print(f"Digitization alert ERROR: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def send_mutation_alert(land_parcel, officer_name, officer_id, mutation_reason):
        """Send alert for mutation request (CRITICAL)"""
        try:
            owner_mobile = land_parcel.current_owner.mobile_number
            owner_name = land_parcel.current_owner.get_full_name()
            ulpid = land_parcel.ulpid
            
            # Send to Owner
            owner_message = f"""Mutation initiated on your land (ULPID {ulpid})
Officer: {officer_name} ({officer_id})
Reason: {mutation_reason}
Press 1 to APPROVE
Press 2 to REJECT
- ILRS System"""
            
            owner_result = send_sms(owner_mobile, owner_message)
            
            # Send to Nominee
            nominee_result = {'success': True, 'message_id': 'no_nominee'}
            try:
                nominee = land_parcel.nominee_relationship.first().nominee
                nominee_message = f"""Mutation initiated on land of {owner_name}
ULPID: {ulpid}
Officer: {officer_name} ({officer_id})
Reason: {mutation_reason}
Press 1 to APPROVE
Press 2 to REJECT
- ILRS System"""
                nominee_result = send_sms(nominee.mobile_number, nominee_message)
            except:
                print("No nominee found for this land parcel")
            
            print(f"Mutation alerts sent for ULPID {ulpid}")
            
            return {
                'owner_result': owner_result,
                'nominee_result': nominee_result,
                'ulpid': ulpid,
                'officer': officer_name,
                'reason': mutation_reason
            }
            
        except Exception as e:
            print(f"Mutation alert ERROR: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def send_blocking_alert(land_parcel, officer_name, officer_id, blocking_reason, legal_reference=""):
        """Send alert for record blocking request"""
        try:
            owner_mobile = land_parcel.current_owner.mobile_number
            ulpid = land_parcel.ulpid
            
            # Send to Owner
            owner_message = f"""Record blocking proposed on your land (ULPID {ulpid})
Officer: {officer_name} ({officer_id})
Reason: {blocking_reason}
Legal Ref: {legal_reference}
Press 1 to ACKNOWLEDGE
Press 2 to CONTEST
- ILRS System"""
            
            owner_result = send_sms(owner_mobile, owner_message)
            
            # Send to Nominee
            nominee_result = {'success': True, 'message_id': 'no_nominee'}
            try:
                nominee = land_parcel.nominee_relationship.first().nominee
                nominee_message = f"""Blocking proposed on land ULPID {ulpid}
Officer: {officer_name} ({officer_id})
Reason: {blocking_reason}
Press 1 to ACKNOWLEDGE
Press 2 to CONTEST
- ILRS System"""
                nominee_result = send_sms(nominee.mobile_number, nominee_message)
            except:
                print("No nominee found for this land parcel")
            
            print(f"Blocking alerts sent for ULPID {ulpid}")
            
            return {
                'owner_result': owner_result,
                'nominee_result': nominee_result,
                'ulpid': ulpid,
                'officer': officer_name,
                'reason': blocking_reason
            }
            
        except Exception as e:
            print(f"Blocking alert ERROR: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def send_sale_alert(land_parcel, officer_name, officer_id):
        """Send alert for sale initiation"""
        try:
            owner_mobile = land_parcel.current_owner.mobile_number
            ulpid = land_parcel.ulpid
            
            # Send to Owner
            owner_message = f"""Sale process initiated on your land (ULPID {ulpid})
Officer: {officer_name} ({officer_id})
Your consent required for proceeding.
Press 1 to APPROVE
Press 2 to REJECT
- ILRS System"""
            
            owner_result = send_sms(owner_mobile, owner_message)
            
            # Send to Nominee
            nominee_result = {'success': True, 'message_id': 'no_nominee'}
            try:
                nominee = land_parcel.nominee_relationship.first().nominee
                nominee_message = f"""Sale process initiated on land ULPID {ulpid}
Officer: {officer_name} ({officer_id})
Your consent required.
Press 1 to APPROVE
Press 2 to REJECT
- ILRS System"""
                nominee_result = send_sms(nominee.mobile_number, nominee_message)
            except:
                print("No nominee found for this land parcel")
            
            print(f"Sale alerts sent for ULPID {ulpid}")
            
            return {
                'owner_result': owner_result,
                'nominee_result': nominee_result,
                'ulpid': ulpid,
                'officer': officer_name
            }
            
        except Exception as e:
            print(f"Sale alert ERROR: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def send_inheritance_alert(land_parcel, officer_name, officer_id):
        """Send alert for inheritance initiation"""
        try:
            owner_mobile = land_parcel.current_owner.mobile_number
            ulpid = land_parcel.ulpid
            
            # Send to Owner
            owner_message = f"""Inheritance process initiated on your land (ULPID {ulpid})
Officer: {officer_name} ({officer_id})
Your consent required for proceeding.
Press 1 to APPROVE
Press 2 to REJECT
- ILRS System"""
            
            owner_result = send_sms(owner_mobile, owner_message)
            
            # Send to Nominee
            nominee_result = {'success': True, 'message_id': 'no_nominee'}
            try:
                nominee = land_parcel.nominee_relationship.first().nominee
                nominee_message = f"""Inheritance process initiated on land ULPID {ulpid}
Officer: {officer_name} ({officer_id})
Your consent required.
Press 1 to APPROVE
Press 2 to REJECT
- ILRS System"""
                nominee_result = send_sms(nominee.mobile_number, nominee_message)
            except:
                print("No nominee found for this land parcel")
            
            print(f"Inheritance alerts sent for ULPID {ulpid}")
            
            return {
                'owner_result': owner_result,
                'nominee_result': nominee_result,
                'ulpid': ulpid,
                'officer': officer_name
            }
            
        except Exception as e:
            print(f"Inheritance alert ERROR: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def send_document_upload_alert(land_parcel, officer_name, officer_id, document_type):
        """Send alert for document upload"""
        try:
            owner_mobile = land_parcel.current_owner.mobile_number
            ulpid = land_parcel.ulpid
            
            # Send to Owner
            owner_message = f"""Document uploaded for your land (ULPID {ulpid})
Type: {document_type}
Officer: {officer_name} ({officer_id})
- ILRS System"""
            
            owner_result = send_sms(owner_mobile, owner_message)
            
            # Send to Nominee
            nominee_result = {'success': True, 'message_id': 'no_nominee'}
            try:
                nominee = land_parcel.nominee_relationship.first().nominee
                nominee_message = f"""Document uploaded for land ULPID {ulpid}
Type: {document_type}
Officer: {officer_name} ({officer_id})
- ILRS System"""
                nominee_result = send_sms(nominee.mobile_number, nominee_message)
            except:
                print("No nominee found for this land parcel")
            
            print(f"Document upload alerts sent for ULPID {ulpid}")
            
            return {
                'owner_result': owner_result,
                'nominee_result': nominee_result,
                'ulpid': ulpid,
                'officer': officer_name,
                'document_type': document_type
            }
            
        except Exception as e:
            print(f"Document upload alert ERROR: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def send_ai_risk_alert(land_parcel, risk_score, risk_reason):
        """Send alert for AI risk analysis"""
        try:
            owner_mobile = land_parcel.current_owner.mobile_number
            ulpid = land_parcel.ulpid
            
            # Send to Owner
            owner_message = f"""AI Risk Analysis for your land (ULPID {ulpid})
Risk Score: {risk_score}/10
Reason: {risk_reason}
This is for information only.
- ILRS System"""
            
            owner_result = send_sms(owner_mobile, owner_message)
            
            # Send to Nominee
            nominee_result = {'success': True, 'message_id': 'no_nominee'}
            try:
                nominee = land_parcel.nominee_relationship.first().nominee
                nominee_message = f"""AI Risk Analysis for land ULPID {ulpid}
Risk Score: {risk_score}/10
Reason: {risk_reason}
- ILRS System"""
                nominee_result = send_sms(nominee.mobile_number, nominee_message)
            except:
                print("No nominee found for this land parcel")
            
            print(f"AI risk alerts sent for ULPID {ulpid}")
            
            return {
                'owner_result': owner_result,
                'nominee_result': nominee_result,
                'ulpid': ulpid,
                'risk_score': risk_score,
                'risk_reason': risk_reason
            }
            
        except Exception as e:
            print(f"AI risk alert ERROR: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def send_consent_update_alert(land_parcel, consent_type, consent_status, user_name):
        """Send alert for consent status updates"""
        try:
            owner_mobile = land_parcel.current_owner.mobile_number
            ulpid = land_parcel.ulpid
            
            # Send to Owner
            owner_message = f"""Consent Update for your land (ULPID {ulpid})
{consent_type}: {consent_status}
By: {user_name}
- ILRS System"""
            
            owner_result = send_sms(owner_mobile, owner_message)
            
            # Send to Nominee
            nominee_result = {'success': True, 'message_id': 'no_nominee'}
            try:
                nominee = land_parcel.nominee_relationship.first().nominee
                nominee_message = f"""Consent Update for land ULPID {ulpid}
{consent_type}: {consent_status}
By: {user_name}
- ILRS System"""
                nominee_result = send_sms(nominee.mobile_number, nominee_message)
            except:
                print("No nominee found for this land parcel")
            
            print(f"Consent update alerts sent for ULPID {ulpid}")
            
            return {
                'owner_result': owner_result,
                'nominee_result': nominee_result,
                'ulpid': ulpid,
                'consent_type': consent_type,
                'consent_status': consent_status
            }
            
        except Exception as e:
            print(f"Consent update alert ERROR: {str(e)}")
            return {'success': False, 'error': str(e)}

# Create global instance
comprehensive_alert_service = ComprehensiveAlertService()
