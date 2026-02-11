"""
Alert utilities for ILRS - Clean implementation
"""

import os
import requests
import hashlib
import phonenumbers
from django.conf import settings

def send_sms(mobile_number, message):
    """
    Send SMS using multiple SMS services - FREE IMPLEMENTATION
    """
    try:
        # Validate mobile number
        if not mobile_number or len(mobile_number) != 10:
            print(f"Invalid mobile number: {mobile_number}")
            return {'success': False, 'error': 'Invalid mobile number'}
        
        # Try TextLocal first (FREE TRIAL)
        textlocal_key = os.environ.get('TEXTLOCAL_API_KEY', '')
        if textlocal_key:
            return send_sms_textlocal(mobile_number, message, textlocal_key)
        
        # Try GupShup (FREE TRIAL)
        gupshup_key = os.environ.get('GUPSHUP_API_KEY', '')
        gupshup_user = os.environ.get('GUPSHUP_USER_NAME', '')
        if gupshup_key and gupshup_user:
            return send_sms_gupshup(mobile_number, message, gupshup_key, gupshup_user)
        
        # Fallback to console logging
        print(f"SMS to {mobile_number}: {message}")
        print("To send real SMS, set TEXTLOCAL_API_KEY or GUPSHUP_API_KEY")
        print("Get FREE API keys from:")
        print("  - TextLocal: https://www.textlocal.in/free-trial/")
        print("  - GupShup: https://www.smsgupshup.com/")
        return {'success': True, 'message_id': 'console_log', 'method': 'console'}
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        return {'success': False, 'error': str(e)}

def send_sms_textlocal(mobile_number, message, api_key):
    """Send SMS using TextLocal API"""
    try:
        url = "https://api.textlocal.in/send/"
        
        payload = {
            'apikey': api_key,
            'numbers': f"91{mobile_number}",
            'message': message,
            'sender': 'ILRS'
        }
        
        print(f"Sending SMS to {mobile_number} via TextLocal...")
        
        response = requests.post(url, data=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            print(f"SUCCESS: SMS sent to {mobile_number}")
            print(f"Message ID: {data.get('message')}")
            print(f"Status: {data.get('status')}")
            
            return {
                'success': True, 
                'message_id': data.get('message'),
                'status': data.get('status'),
                'method': 'textlocal'
            }
        else:
            print(f"FAILED: HTTP {response.status_code}")
            print(f"Response: {response.text}")
            return {
                'success': False, 
                'error': response.text,
                'status_code': response.status_code,
                'method': 'textlocal'
            }
            
    except Exception as e:
        print(f"TextLocal ERROR: {str(e)}")
        return {'success': False, 'error': str(e), 'method': 'textlocal'}

def send_sms_gupshup(mobile_number, message, api_key, user_name):
    """Send SMS using GupShup API"""
    try:
        url = "https://media.smsgupshup.com/GatewayAPI/rest"
        
        payload = {
            'userid': user_name,
            'password': api_key,
            'send_to': f"91{mobile_number}",
            'method': 'sendMessage',
            'msg': message,
            'msg_type': 'TEXT'
        }
        
        print(f"Sending SMS to {mobile_number} via GupShup...")
        
        response = requests.post(url, data=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.text
            print(f"SUCCESS: SMS sent to {mobile_number}")
            print(f"Response: {data}")
            
            return {
                'success': True, 
                'message_id': 'gupshup_success',
                'status': data,
                'method': 'gupshup'
            }
        else:
            print(f"FAILED: HTTP {response.status_code}")
            print(f"Response: {response.text}")
            return {
                'success': False, 
                'error': response.text,
                'status_code': response.status_code,
                'method': 'gupshup'
            }
            
    except Exception as e:
        print(f"GupShup ERROR: {str(e)}")
        return {'success': False, 'error': str(e), 'method': 'gupshup'}

# Placeholder functions for other utilities
def send_ivr_call(mobile_number, message):
    """Placeholder for IVR call functionality"""
    print(f"IVR call to {mobile_number}: {message}")
    return {'success': True, 'message_id': 'ivr_placeholder'}

def initiate_ussd_session(mobile_number, menu_id):
    """Placeholder for USSD session functionality"""
    print(f"USSD session to {mobile_number}: menu {menu_id}")
    return {'success': True, 'session_id': 'ussd_placeholder'}

def format_currency_for_sms(amount):
    """Format currency amount for SMS display"""
    return f"₹{amount:,.2f}"
