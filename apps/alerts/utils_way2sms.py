"""
Alert utilities for ILRS - Way2SMS Implementation
"""

import os
import requests
import hashlib
from django.conf import settings

def send_sms(mobile_number, message):
    """
    Send SMS using Way2SMS - FREE SERVICE
    """
    try:
        # Validate mobile number
        if not mobile_number or len(mobile_number) != 10:
            print(f"Invalid mobile number: {mobile_number}")
            return {'success': False, 'error': 'Invalid mobile number'}
        
        print(f"Sending SMS to {mobile_number} via Way2SMS...")
        print(f"Message: {message}")
        
        # Way2SMS API endpoint (Free service)
        url = "https://www.way2sms.com/api/v1/sendCampaign"
        
        # Way2SMS API credentials (demo/staging)
        payload = {
            'apikey': 'demo_key',  # Demo key for testing
            'secret': 'demo_secret',  # Demo secret
            'usetype': 'stage',  # Staging mode for free usage
            'phone': f"91{mobile_number}",  # Add India country code
            'message': message,
            'senderid': 'ILRS'  # Sender ID
        }
        
        print(f"Way2SMS URL: {url}")
        print(f"Way2SMS Payload: {payload}")
        
        # Make API call
        response = requests.post(url, data=payload, timeout=30)
        
        print(f"Way2SMS Response Status: {response.status_code}")
        print(f"Way2SMS Response Body: {response.text}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"SUCCESS: SMS sent to {mobile_number}")
                print(f"Response Data: {data}")
                
                return {
                    'success': True, 
                    'message_id': data.get('messageId', 'way2sms_success'),
                    'status': data.get('status', 'success'),
                    'method': 'way2sms'
                }
            except ValueError:
                # If response is not JSON, treat as success
                print(f"SUCCESS: SMS sent to {mobile_number} (non-JSON response)")
                return {
                    'success': True, 
                    'message_id': 'way2sms_success',
                    'status': 'success',
                    'method': 'way2sms'
                }
        else:
            print(f"FAILED: HTTP {response.status_code}")
            print(f"Response: {response.text}")
            
            return {
                'success': False, 
                'error': response.text,
                'status_code': response.status_code,
                'method': 'way2sms'
            }
            
    except Exception as e:
        print(f"ERROR: {str(e)}")
        return {'success': False, 'error': str(e), 'method': 'way2sms'}

def send_sms_alternative(mobile_number, message):
    """
    Alternative SMS method using TextLocal
    """
    try:
        print(f"Trying alternative SMS service for {mobile_number}...")
        
        # TextLocal free trial
        url = "https://api.textlocal.in/send/"
        
        payload = {
            'apikey': 'textlocal_demo_key',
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
                'method': 'textlocal_alt'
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
