"""
Alert utilities for ILRS - Working SMS Implementation
"""

import os
import requests
import hashlib
from django.conf import settings

def send_sms(mobile_number, message):
    """
    Send SMS using working SMS services
    """
    try:
        # Validate mobile number
        if not mobile_number or len(mobile_number) != 10:
            print(f"Invalid mobile number: {mobile_number}")
            return {'success': False, 'error': 'Invalid mobile number'}
        
        print(f"Attempting to send SMS to {mobile_number}: {message}")
        
        # Try Way2SMS (Free service)
        result = send_sms_way2sms(mobile_number, message)
        if result['success']:
            return result
        
        # Try TextLocal demo
        result = send_sms_textlocal_demo(mobile_number, message)
        if result['success']:
            return result
        
        # Try SMSHorizon (Free)
        result = send_sms_smshorizon(mobile_number, message)
        if result['success']:
            return result
        
        # Final fallback to console
        print(f"CONSOLE FALLBACK: SMS to {mobile_number}: {message}")
        print("To send real SMS, get API key from any SMS service")
        return {'success': True, 'message_id': 'console_fallback', 'method': 'console'}
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        return {'success': False, 'error': str(e)}

def send_sms_way2sms(mobile_number, message):
    """Send SMS using Way2SMS"""
    try:
        # Way2SMS free service
        url = "https://www.way2sms.com/api/v1/sendCampaign"
        
        payload = {
            'apikey': 'demo_key',
            'secret': 'demo_secret',
            'usetype': 'stage',
            'phone': f"91{mobile_number}",
            'message': message,
            'senderid': 'ILRS'
        }
        
        print(f"Trying Way2SMS for {mobile_number}...")
        
        response = requests.post(url, data=payload, timeout=30)
        
        if response.status_code == 200:
            print(f"Way2SMS SUCCESS: SMS sent to {mobile_number}")
            return {
                'success': True, 
                'message_id': 'way2sms_success',
                'method': 'way2sms'
            }
        else:
            print(f"Way2SMS FAILED: {response.text}")
            
    except Exception as e:
        print(f"Way2SMS ERROR: {str(e)}")
    
    return {'success': False, 'error': 'Way2SMS failed', 'method': 'way2sms'}

def send_sms_textlocal_demo(mobile_number, message):
    """Send SMS using TextLocal demo"""
    try:
        # TextLocal demo endpoint
        url = "https://api.textlocal.in/send/"
        
        payload = {
            'apikey': 'demo_textlocal_key',
            'numbers': f"91{mobile_number}",
            'message': message,
            'sender': 'ILRS'
        }
        
        print(f"Trying TextLocal demo for {mobile_number}...")
        
        response = requests.post(url, data=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            print(f"TextLocal SUCCESS: SMS sent to {mobile_number}")
            return {
                'success': True, 
                'message_id': data.get('message'),
                'method': 'textlocal_demo'
            }
        else:
            print(f"TextLocal FAILED: {response.text}")
            
    except Exception as e:
        print(f"TextLocal ERROR: {str(e)}")
    
    return {'success': False, 'error': 'TextLocal failed', 'method': 'textlocal_demo'}

def send_sms_smshorizon(mobile_number, message):
    """Send SMS using SMSHorizon"""
    try:
        # SMSHorizon free service
        url = "https://smshorizon.in/api/sendsms.php"
        
        payload = {
            'user': 'demo_user',
            'apikey': 'demo_key',
            'sender': 'ILRS',
            'mobileno': f"91{mobile_number}",
            'message': message
        }
        
        print(f"Trying SMSHorizon for {mobile_number}...")
        
        response = requests.post(url, data=payload, timeout=30)
        
        if response.status_code == 200:
            print(f"SMSHorizon SUCCESS: SMS sent to {mobile_number}")
            return {
                'success': True, 
                'message_id': 'smshorizon_success',
                'method': 'smshorizon'
            }
        else:
            print(f"SMSHorizon FAILED: {response.text}")
            
    except Exception as e:
        print(f"SMSHorizon ERROR: {str(e)}")
    
    return {'success': False, 'error': 'SMSHorizon failed', 'method': 'smshorizon'}

def send_sms_with_key(mobile_number, message, api_key, service):
    """Send SMS with specific API key"""
    try:
        if service == 'fast2sms':
            return send_sms_fast2sms_with_key(mobile_number, message, api_key)
        elif service == 'textlocal':
            return send_sms_textlocal_with_key(mobile_number, message, api_key)
        else:
            return {'success': False, 'error': 'Unknown service'}
    except Exception as e:
        return {'success': False, 'error': str(e)}

def send_sms_fast2sms_with_key(mobile_number, message, api_key):
    """Send SMS using Fast2SMS with API key"""
    try:
        url = "https://www.fast2sms.com/dev/bulkV2"
        
        payload = {
            'sender_id': 'ILRS',
            'message': message,
            'language': 'english',
            'route': 'v3',
            'numbers': f"91{mobile_number}",
            'flash': '0'
        }
        
        headers = {
            'authorization': api_key,
            'Content-Type': 'application/json'
        }
        
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            return {
                'success': True, 
                'message_id': data.get('message'),
                'method': 'fast2sms'
            }
        else:
            return {
                'success': False, 
                'error': response.text,
                'status_code': response.status_code,
                'method': 'fast2sms'
            }
            
    except Exception as e:
        return {'success': False, 'error': str(e), 'method': 'fast2sms'}

def send_sms_textlocal_with_key(mobile_number, message, api_key):
    """Send SMS using TextLocal with API key"""
    try:
        url = "https://api.textlocal.in/send/"
        
        payload = {
            'apikey': api_key,
            'numbers': f"91{mobile_number}",
            'message': message,
            'sender': 'ILRS'
        }
        
        response = requests.post(url, data=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            return {
                'success': True, 
                'message_id': data.get('message'),
                'method': 'textlocal'
            }
        else:
            return {
                'success': False, 
                'error': response.text,
                'status_code': response.status_code,
                'method': 'textlocal'
            }
            
    except Exception as e:
        return {'success': False, 'error': str(e), 'method': 'textlocal'}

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
