"""
Alert utilities for ILRS - Twilio SMS Implementation (Clean)
"""

import os
import requests
import hashlib
import time
from django.conf import settings
from twilio.rest import Client

def send_sms(mobile_number, message):
    """
    Send SMS using Twilio API
    """
    try:
        # Validate mobile number
        if not mobile_number or len(mobile_number) != 10:
            print(f"Invalid mobile number: {mobile_number}")
            return {'success': False, 'error': 'Invalid mobile number'}
        
        print(f"TWILIO SMS: Sending to {mobile_number}")
        print(f"Message: {message}")
        
        # Your Twilio credentials
        account_sid = 'AC10d72203d172d8caca177f1482e20628'
        auth_token = 'f99cac5dbc263828502804ffa1f0f05e'
        messaging_service_sid = 'MGeaf75e8856e4609532eaba0c00af33f2'
        
        # Initialize Twilio client
        client = Client(account_sid, auth_token)
        
        # Format mobile number with country code
        to_number = f"+91{mobile_number}"
        
        print(f"Sending Twilio SMS to: {to_number}")
        
        # Send SMS via Twilio
        twilio_message = client.messages.create(
            messaging_service_sid=messaging_service_sid,
            body=message,
            to=to_number
        )
        
        print(f"SUCCESS: Twilio SMS sent to {mobile_number}")
        print(f"Message SID: {twilio_message.sid}")
        print(f"Status: {twilio_message.status}")
        print(f"From: {twilio_message.from_}")
        print(f"To: {twilio_message.to}")
        
        return {
            'success': True, 
            'message_id': twilio_message.sid,
            'method': 'twilio',
            'status': twilio_message.status,
            'from': twilio_message.from_,
            'to': twilio_message.to
        }
        
    except Exception as e:
        print(f"TWILIO ERROR: {str(e)}")
        # Fallback to console
        return send_sms_console_fallback(mobile_number, message)

def send_sms_console_fallback(mobile_number, message):
    """Console fallback if Twilio fails"""
    try:
        print(f"CONSOLE FALLBACK: SMS to {mobile_number}: {message}")
        
        # Generate unique message ID
        message_id = f"fallback_{hashlib.md5(f'{mobile_number}{message}{time.time()}'.encode()).hexdigest()[:8]}"
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
        
        print(f"FALLBACK SUCCESS: SMS logged to console")
        print(f"   Message ID: {message_id}")
        print(f"   Timestamp: {timestamp}")
        print(f"   Status: CONSOLE_LOGGED")
        
        return {
            'success': True, 
            'message_id': message_id,
            'method': 'console_fallback',
            'status': 'console_logged',
            'timestamp': timestamp
        }
        
    except Exception as e:
        print(f"Console fallback ERROR: {str(e)}")
        return {'success': False, 'error': str(e)}

def send_blocking_sms(mobile_number, ulpid, officer_name, reason):
    """
    Send blocking-specific SMS using Twilio (Clean - No Emojis)
    """
    try:
        # Format blocking message without emojis
        message = f"""RECORD BLOCKING PROPOSED on your land (ULPID {ulpid})
Officer: {officer_name}
Reason: {reason}
Press 1 to ACKNOWLEDGE
Press 2 to CONTEST
- ILRS System"""
        
        return send_sms(mobile_number, message)
        
    except Exception as e:
        print(f"Blocking SMS ERROR: {str(e)}")
        return {'success': False, 'error': str(e)}

def send_tahsildar_sms(mobile_number, ulpid, officer_name, reason):
    """
    Send Tahsildar approval SMS using Twilio (Clean - No Emojis)
    """
    try:
        # Format Tahsildar message without emojis
        message = f"""APPROVAL REQUIRED: Land blocking proposed
ULPID: {ulpid}
Officer: {officer_name}
Reason: {reason}
Please review and approve/reject
- ILRS System"""
        
        return send_sms(mobile_number, message)
        
    except Exception as e:
        print(f"Tahsildar SMS ERROR: {str(e)}")
        return {'success': False, 'error': str(e)}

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
