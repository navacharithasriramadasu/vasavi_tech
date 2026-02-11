"""
Utility functions for authentication and communication
"""

import random
import string
import requests
import phonenumbers
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
import hashlib
import json


def generate_otp(length=6):
    """
    Generate a secure OTP
    """
    return ''.join(random.choices(string.digits, k=length))


def generate_session_token():
    """
    Generate a secure session token
    """
    return ''.join(random.choices(string.ascii_letters + string.digits, k=32))


def hash_ip_address(ip_address):
    """
    Hash IP address for privacy
    """
    return hashlib.sha256(ip_address.encode()).hexdigest()


def send_sms(mobile_number, message):
    """
    Send SMS using government gateway (mocked)
    """
    try:
        # Validate mobile number
        parsed_number = phonenumbers.parse(mobile_number, None)
        if not phonenumbers.is_valid_number(parsed_number):
            return {'success': False, 'error': 'Invalid mobile number'}
        
        # Mock SMS gateway call
        if settings.DEBUG:
            # In development, just log the message
            print(f"SMS to {mobile_number}: {message}")
            return {'success': True, 'message_id': f"mock_{random.randint(1000, 9999)}"}
        
        # Production SMS gateway integration
        payload = {
            'mobile_number': mobile_number,
            'message': message,
            'sender_id': 'ILRS-GOV',
            'template_id': 'land_registry_alert'
        }
        
        response = requests.post(
            settings.SMS_GATEWAY_URL,
            json=payload,
            headers={'Authorization': f'Bearer {settings.SMS_GATEWAY_TOKEN}'},
            timeout=30
        )
        
        if response.status_code == 200:
            return {'success': True, 'message_id': response.json().get('message_id')}
        else:
            return {'success': False, 'error': response.text}
            
    except Exception as e:
        return {'success': False, 'error': str(e)}


def send_ivr_call(mobile_number, ivr_flow_id, variables=None):
    """
    Initiate IVR call for feature phone users
    """
    try:
        # Validate mobile number
        parsed_number = phonenumbers.parse(mobile_number, None)
        if not phonenumbers.is_valid_number(parsed_number):
            return {'success': False, 'error': 'Invalid mobile number'}
        
        # Mock IVR gateway call
        if settings.DEBUG:
            print(f"IVR Call to {mobile_number}: Flow {ivr_flow_id}")
            return {'success': True, 'call_id': f"mock_ivr_{random.randint(1000, 9999)}"}
        
        # Production IVR gateway integration
        payload = {
            'mobile_number': mobile_number,
            'ivr_flow_id': ivr_flow_id,
            'variables': variables or {},
            'priority': 'high',
            'retry_attempts': 3
        }
        
        response = requests.post(
            settings.IVR_GATEWAY_URL,
            json=payload,
            headers={'Authorization': f'Bearer {settings.IVR_GATEWAY_TOKEN}'},
            timeout=30
        )
        
        if response.status_code == 200:
            return {'success': True, 'call_id': response.json().get('call_id')}
        else:
            return {'success': False, 'error': response.text}
            
    except Exception as e:
        return {'success': False, 'error': str(e)}


def initiate_ussd_session(mobile_number, ussd_service_code, initial_menu='main'):
    """
    Initiate USSD session for feature phone users
    """
    try:
        # Validate mobile number
        parsed_number = phonenumbers.parse(mobile_number, None)
        if not phonenumbers.is_valid_number(parsed_number):
            return {'success': False, 'error': 'Invalid mobile number'}
        
        # Mock USSD gateway call
        if settings.DEBUG:
            print(f"USSD Session for {mobile_number}: Service {ussd_service_code}")
            return {'success': True, 'session_id': f"mock_ussd_{random.randint(1000, 9999)}"}
        
        # Production USSD gateway integration
        payload = {
            'mobile_number': mobile_number,
            'ussd_service_code': ussd_service_code,
            'initial_menu': initial_menu,
            'session_timeout': settings.USSD_SESSION_TIMEOUT
        }
        
        response = requests.post(
            settings.USSD_GATEWAY_URL,
            json=payload,
            headers={'Authorization': f'Bearer {settings.USSD_GATEWAY_TOKEN}'},
            timeout=30
        )
        
        if response.status_code == 200:
            return {'success': True, 'session_id': response.json().get('session_id')}
        else:
            return {'success': False, 'error': response.text}
            
    except Exception as e:
        return {'success': False, 'error': str(e)}


def validate_aadhaar(aadhaar_number):
    """
    Validate Aadhaar number using government API (mocked)
    """
    try:
        if not aadhaar_number or len(aadhaar_number) != 12 or not aadhaar_number.isdigit():
            return {'valid': False, 'error': 'Invalid Aadhaar format'}
        
        # Mock Aadhaar validation
        if settings.DEBUG:
            # In development, accept any valid format
            return {'valid': True, 'name': 'Mock User', 'dob': '01-01-1980'}
        
        # Production Aadhaar validation API
        payload = {
            'aadhaar_number': aadhaar_number,
            'purpose': 'land_registry_verification'
        }
        
        response = requests.post(
            settings.AADHAAR_VALIDATION_URL,
            json=payload,
            headers={'Authorization': f'Bearer {settings.AADHAAR_API_TOKEN}'},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            return {
                'valid': data.get('valid', False),
                'name': data.get('name'),
                'dob': data.get('date_of_birth'),
                'error': data.get('error')
            }
        else:
            return {'valid': False, 'error': 'Aadhaar validation failed'}
            
    except Exception as e:
        return {'valid': False, 'error': str(e)}


def get_location_from_ip(ip_address):
    """
    Get location information from IP address
    """
    try:
        # Mock location service
        if settings.DEBUG:
            return {
                'country': 'India',
                'state': 'Andhra Pradesh',
                'city': 'Visakhapatnam',
                'latitude': 17.6868,
                'longitude': 83.2185
            }
        
        # Production location service
        response = requests.get(
            f"https://ipapi.co/{ip_address}/json/",
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            return {
                'country': data.get('country_name'),
                'state': data.get('region'),
                'city': data.get('city'),
                'latitude': data.get('latitude'),
                'longitude': data.get('longitude')
            }
        else:
            return None
            
    except Exception:
        return None


def detect_device_type(user_agent):
    """
    Detect device type from user agent string
    """
    user_agent = user_agent.lower()
    
    if any(keyword in user_agent for keyword in ['nokia', 'samsung', 'feature phone']):
        return 'FEATURE_PHONE'
    elif any(keyword in user_agent for keyword in ['mobile', 'android', 'iphone']):
        return 'MOBILE'
    elif any(keyword in user_agent for keyword in ['tablet', 'ipad']):
        return 'TABLET'
    else:
        return 'DESKTOP'


def calculate_risk_score(user, action_type, context=None):
    """
    Calculate risk score for user actions
    """
    risk_score = 0.0
    
    # Base risk by action type
    action_risks = {
        'mutation_initiation': 30.0,
        'record_blocking': 50.0,
        'ownership_transfer': 70.0,
        'document_upload': 20.0,
        'profile_update': 10.0
    }
    
    risk_score += action_risks.get(action_type, 25.0)
    
    # User type risk
    if user.user_type == 'LAND_OWNER':
        risk_score += 0.0
    elif user.user_type in ['VRO', 'TAHSILDAR']:
        risk_score += 10.0
    elif user.user_type == 'RDO':
        risk_score += 5.0
    
    # Account age risk
    account_age = timezone.now() - user.created_at
    if account_age.days < 30:
        risk_score += 20.0
    elif account_age.days < 90:
        risk_score += 10.0
    
    # Verification status risk
    if not user.mobile_verified:
        risk_score += 30.0
    if not user.is_kyc_verified:
        risk_score += 15.0
    
    # Failed login attempts risk
    if user.failed_login_attempts > 0:
        risk_score += min(user.failed_login_attempts * 5, 25.0)
    
    # Context-based risk
    if context:
        # Unusual location
        if context.get('unusual_location'):
            risk_score += 15.0
        
        # Unusual device
        if context.get('unusual_device'):
            risk_score += 10.0
        
        # Off-hours activity
        if context.get('off_hours'):
            risk_score += 5.0
        
        # High-value transaction
        if context.get('high_value'):
            risk_score += 20.0
    
    return min(risk_score, 100.0)  # Cap at 100


def format_indian_currency(amount):
    """
    Format amount in Indian currency format
    """
    try:
        amount = float(amount)
        if amount >= 10000000:  # Crore
            return f"₹{amount/10000000:.2f} Cr"
        elif amount >= 100000:  # Lakh
            return f"₹{amount/100000:.2f} L"
        else:
            return f"₹{amount:,.2f}"
    except (ValueError, TypeError):
        return "₹0.00"


def validate_pincode(pincode):
    """
    Validate Indian PIN code
    """
    if not pincode or len(pincode) != 6 or not pincode.isdigit():
        return False
    
    # Basic PIN code validation (first digit should be 1-9)
    return pincode[0] in '123456789'


def generate_ulpid(district_code, taluk_code, village_code, survey_number):
    """
    Generate Unique Land Parcel ID (ULPID)
    Format: ST-DIST-TALUK-VILL-SURV-SEQ
    """
    import uuid
    
    # Generate sequence number
    sequence = str(uuid.uuid4().int)[:8].upper()
    
    return f"AP-{district_code}-{taluk_code}-{village_code}-{survey_number}-{sequence}"


def encrypt_sensitive_data(data):
    """
    Encrypt sensitive data for storage
    """
    from cryptography.fernet import Fernet
    
    try:
        f = Fernet(settings.FIELD_ENCRYPTION_KEY)
        if isinstance(data, str):
            return f.encrypt(data.encode()).decode()
        else:
            return f.encrypt(json.dumps(data).encode()).decode()
    except Exception:
        return None


def decrypt_sensitive_data(encrypted_data):
    """
    Decrypt sensitive data
    """
    from cryptography.fernet import Fernet
    
    try:
        f = Fernet(settings.FIELD_ENCRYPTION_KEY)
        decrypted = f.decrypt(encrypted_data.encode()).decode()
        
        # Try to parse as JSON first
        try:
            return json.loads(decrypted)
        except json.JSONDecodeError:
            return decrypted
    except Exception:
        return None
