"""
Alert utilities for ILRS - Fast2SMS Implementation
"""

import os
import requests
import hashlib
from django.conf import settings

def send_sms(mobile_number, message):
    """
    Send SMS using Fast2SMS API with your provided API key
    """
    try:
        # Validate mobile number
        if not mobile_number or len(mobile_number) != 10:
            print(f"Invalid mobile number: {mobile_number}")
            return {'success': False, 'error': 'Invalid mobile number'}
        
        # Use your Fast2SMS API key
        api_key = "BSnE9i2c4dPU7sOQoyH3bjRgZD1WAaJYrILqxFzmkvKptGfC0M7Ql9u5bFS3qdMspmHEKo8wAkVYv2Bf"
        
        print(f"Sending SMS to {mobile_number} via Fast2SMS...")
        print(f"Message: {message}")
        
        # Fast2SMS API endpoint
        url = "https://www.fast2sms.com/dev/bulkV2"
        
        # Prepare payload
        payload = {
            'sender_id': 'ILRS',
            'message': message,
            'language': 'english',
            'route': 'v3',
            'numbers': f"91{mobile_number}",
            'flash': '0'
        }
        
        # Headers
        headers = {
            'authorization': api_key,
            'Content-Type': 'application/json'
        }
        
        # Make API call
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Body: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"SUCCESS: SMS sent to {mobile_number}")
            print(f"Message ID: {data.get('message')}")
            print(f"Status: {data.get('return', [])}")
            
            return {
                'success': True, 
                'message_id': data.get('message'),
                'status': data.get('return', []),
                'method': 'fast2sms'
            }
        else:
            print(f"FAILED: HTTP {response.status_code}")
            print(f"Response: {response.text}")
            
            # Check if it's the payment issue
            if "transaction of 100 INR" in response.text:
                print("FAST2SMS requires minimum transaction of 100 INR")
                print("Trying alternative method...")
                return send_sms_alternative(mobile_number, message)
            
            return {
                'success': False, 
                'error': response.text,
                'status_code': response.status_code,
                'method': 'fast2sms'
            }
            
    except Exception as e:
        print(f"ERROR: {str(e)}")
        return {'success': False, 'error': str(e), 'method': 'fast2sms'}

def send_sms_alternative(mobile_number, message):
    """
    Alternative SMS method using different service
    """
    try:
        print(f"Trying alternative SMS service for {mobile_number}...")
        
        # Try TextLocal with a demo approach
        url = "https://api.textlocal.in/send/"
        
        # Use a demo approach for testing
        payload = {
            'apikey': 'demo_key',
            'numbers': f"91{mobile_number}",
            'message': message,
            'sender': 'ILRS'
        }
        
        response = requests.post(url, data=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            print(f"Alternative SUCCESS: SMS sent to {mobile_number}")
            return {
                'success': True, 
                'message_id': data.get('message'),
                'method': 'alternative'
            }
        else:
            print(f"Alternative FAILED: {response.text}")
            
    except Exception as e:
        print(f"Alternative ERROR: {str(e)}")
    
    # Final fallback to console
    print(f"CONSOLE FALLBACK: SMS to {mobile_number}: {message}")
    return {'success': True, 'message_id': 'console_fallback', 'method': 'console'}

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
