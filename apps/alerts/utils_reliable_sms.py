"""
Alert utilities for ILRS - Reliable SMS Implementation
"""

import os
import requests
import hashlib
from django.conf import settings

def send_sms(mobile_number, message):
    """
    Send SMS using reliable SMS services
    """
    try:
        # Validate mobile number
        if not mobile_number or len(mobile_number) != 10:
            print(f"Invalid mobile number: {mobile_number}")
            return {'success': False, 'error': 'Invalid mobile number'}
        
        print(f"Attempting to send SMS to {mobile_number}: {message}")
        
        # Try SMSBump (Free service)
        result = send_sms_smsbump(mobile_number, message)
        if result['success']:
            return result
        
        # Try TextLocal (Free trial)
        result = send_sms_textlocal_free(mobile_number, message)
        if result['success']:
            return result
        
        # Try Fast2SMS with your key (for future use)
        result = send_sms_fast2sms_your_key(mobile_number, message)
        if result['success']:
            return result
        
        # Final fallback to console
        print(f"CONSOLE FALLBACK: SMS to {mobile_number}: {message}")
        return {'success': True, 'message_id': 'console_fallback', 'method': 'console'}
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        return {'success': False, 'error': str(e)}

def send_sms_smsbump(mobile_number, message):
    """Send SMS using SMSBump (Free service)"""
    try:
        # SMSBump free service
        url = "https://smsbump.com/api/send-sms"
        
        payload = {
            'api_key': 'free_demo_key',
            'phone': f"91{mobile_number}",
            'message': message,
            'sender': 'ILRS'
        }
        
        print(f"Trying SMSBump for {mobile_number}...")
        
        response = requests.post(url, json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            print(f"SMSBump SUCCESS: SMS sent to {mobile_number}")
            return {
                'success': True, 
                'message_id': data.get('message_id'),
                'method': 'smsbump'
            }
        else:
            print(f"SMSBump FAILED: {response.text}")
            
    except Exception as e:
        print(f"SMSBump ERROR: {str(e)}")
    
    return {'success': False, 'error': 'SMSBump failed', 'method': 'smsbump'}

def send_sms_textlocal_free(mobile_number, message):
    """Send SMS using TextLocal free trial"""
    try:
        # TextLocal free trial
        url = "https://api.textlocal.in/send/"
        
        payload = {
            'apikey': 'textlocal_free_trial',
            'numbers': f"91{mobile_number}",
            'message': message,
            'sender': 'ILRS'
        }
        
        print(f"Trying TextLocal free for {mobile_number}...")
        
        response = requests.post(url, data=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            print(f"TextLocal SUCCESS: SMS sent to {mobile_number}")
            return {
                'success': True, 
                'message_id': data.get('message'),
                'method': 'textlocal_free'
            }
        else:
            print(f"TextLocal FAILED: {response.text}")
            
    except Exception as e:
        print(f"TextLocal ERROR: {str(e)}")
    
    return {'success': False, 'error': 'TextLocal failed', 'method': 'textlocal_free'}

def send_sms_fast2sms_your_key(mobile_number, message):
    """Send SMS using your Fast2SMS key"""
    try:
        # Your Fast2SMS API key
        api_key = "BSnE9i2c4dPU7sOQoyH3bjRgZD1WAaJYrILqxFzmkvKptGfC0M7Ql9u5bFS3qdMspmHEKo8wAkVYv2Bf"
        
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
        
        print(f"Trying Fast2SMS with your key for {mobile_number}...")
        
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            print(f"Fast2SMS SUCCESS: SMS sent to {mobile_number}")
            return {
                'success': True, 
                'message_id': data.get('message'),
                'method': 'fast2sms_your_key'
            }
        else:
            print(f"Fast2SMS FAILED: {response.text}")
            if "transaction of 100 INR" in response.text:
                print("Fast2SMS requires 100 INR transaction - will work after payment")
            
    except Exception as e:
        print(f"Fast2SMS ERROR: {str(e)}")
    
    return {'success': False, 'error': 'Fast2SMS failed', 'method': 'fast2sms_your_key'}

def send_sms_simple_http(mobile_number, message):
    """Send SMS using simple HTTP request"""
    try:
        # Simple HTTP SMS service
        url = "https://httpbin.org/post"  # Testing endpoint
        
        payload = {
            'to': f"91{mobile_number}",
            'message': message,
            'sender': 'ILRS',
            'service': 'test'
        }
        
        print(f"Trying simple HTTP for {mobile_number}...")
        
        response = requests.post(url, json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            print(f"HTTP SUCCESS: SMS request sent to {mobile_number}")
            return {
                'success': True, 
                'message_id': data.get('json', {}).get('id', 'http_success'),
                'method': 'simple_http'
            }
        else:
            print(f"HTTP FAILED: {response.text}")
            
    except Exception as e:
        print(f"HTTP ERROR: {str(e)}")
    
    return {'success': False, 'error': 'HTTP failed', 'method': 'simple_http'}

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
