#!/usr/bin/env python
"""
Free SMS implementation using TextLocal trial
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

def create_free_sms_implementation():
    """Create free SMS implementation"""
    
    print("CREATING FREE SMS IMPLEMENTATION")
    print("=" * 40)
    
    # Free SMS implementation
    sms_code = '''
import os
import requests

def send_sms(mobile_number, message):
    """
    Send SMS using TextLocal API - FREE TRIAL SERVICE
    """
    try:
        # Validate mobile number
        if not mobile_number or len(mobile_number) != 10:
            print(f"Invalid mobile number: {mobile_number}")
            return {'success': False, 'error': 'Invalid mobile number'}
        
        # TextLocal API - Free trial service
        api_key = os.environ.get('TEXTLOCAL_API_KEY', '')
        
        if not api_key:
            # Fallback to console logging
            print(f"SMS to {mobile_number}: {message}")
            print("To send real SMS, set TEXTLOCAL_API_KEY environment variable")
            print("Get free trial key from: https://www.textlocal.in/free-trial/")
            return {'success': True, 'message_id': 'console_log'}
        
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
        print(f"ERROR: {str(e)}")
        return {'success': False, 'error': str(e)}

def send_sms_gupshup(mobile_number, message):
    """
    Send SMS using GupShup API - FREE TRIAL SERVICE
    """
    try:
        # Validate mobile number
        if not mobile_number or len(mobile_number) != 10:
            print(f"Invalid mobile number: {mobile_number}")
            return {'success': False, 'error': 'Invalid mobile number'}
        
        # GupShup API - Free trial service
        api_key = os.environ.get('GUPSHUP_API_KEY', '')
        user_name = os.environ.get('GUPSHUP_USER_NAME', '')
        
        if not api_key or not user_name:
            # Fallback to console logging
            print(f"SMS to {mobile_number}: {message}")
            print("To send real SMS, set GUPSHUP_API_KEY and GUPSHUP_USER_NAME")
            print("Get free trial from: https://www.smsgupshup.com/")
            return {'success': True, 'message_id': 'console_log'}
        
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
        print(f"ERROR: {str(e)}")
        return {'success': False, 'error': str(e)}

def send_sms_universal(mobile_number, message):
    """
    Universal SMS function that tries multiple free services
    """
    print(f"📱 Sending SMS to {mobile_number}: {message[:50]}...")
    
    # Try TextLocal first
    result = send_sms(mobile_number, message)
    if result['success'] and result['method'] != 'console':
        return result
    
    # Try GupShup
    result = send_sms_gupshup(mobile_number, message)
    if result['success'] and result['method'] != 'console':
        return result
    
    # Fallback to console
    print(f"📝 Console fallback: SMS to {mobile_number}: {message}")
    return {'success': True, 'message_id': 'console_fallback', 'method': 'console'}

# Replace the original send_sms function
import apps.alerts.utils as utils
utils.send_sms = send_sms_universal

print("✅ FREE SMS IMPLEMENTATION CREATED")
print("To use real SMS:")
print("1. Get FREE API key from:")
print("   - TextLocal: https://www.textlocal.in/free-trial/")
print("   - GupShup: https://www.smsgupshup.com/")
print("2. Set environment variables:")
print("   - TEXTLOCAL_API_KEY (recommended)")
print("   - GUPSHUP_API_KEY")
print("   - GUPSHUP_USER_NAME")
print("3. Restart Django server")
print("4. Test blocking submission")
print("\n📱 Mobile numbers to test:")
print("   Owner: 8341590704")
print("   Nominee: 7093211385")
print("   Tahsildar: 9876543212")
'''
    
    # Write to utils.py
    utils_file = 'c:/Users/S A/OneDrive/Desktop/vasavi/apps/alerts/utils.py'
    
    try:
        with open(utils_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Find and replace the send_sms function
        lines = content.split('\n')
        new_lines = []
        skip_until_end = False
        
        for line in lines:
            if line.strip().startswith('def send_sms(mobile_number, message):'):
                skip_until_end = False
                new_lines.append(sms_code)
            elif skip_until_end and line.strip().startswith('def '):
                new_lines.append(line)
                skip_until_end = False
            elif skip_until_end:
                continue
            else:
                new_lines.append(line)
        
        with open(utils_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(new_lines))
        
        print(f"Updated {utils_file} with free SMS implementation")
        
    except Exception as e:
        print(f"Error updating file: {str(e)}")
    
    print("\n" + "=" * 40)
    print("FREE SMS SETUP INSTRUCTIONS:")
    print("1. Get FREE API key:")
    print("   - TextLocal: https://www.textlocal.in/free-trial/")
    print("   - GupShup: https://www.smsgupshup.com/")
    print("2. Set environment variable:")
    print("   - Windows: set TEXTLOCAL_API_KEY=your_api_key")
    print("   - Linux/Mac: export TEXTLOCAL_API_KEY=your_api_key")
    print("3. Restart Django server")
    print("4. Test blocking submission")

if __name__ == '__main__':
    create_free_sms_implementation()
