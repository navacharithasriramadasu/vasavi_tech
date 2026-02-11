#!/usr/bin/env python
"""
Simple real SMS implementation for ILRS
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

def create_simple_real_sms():
    """Create simple real SMS implementation"""
    
    print("CREATING SIMPLE REAL SMS")
    print("=" * 40)
    
    # Simple SMS implementation
    sms_code = '''
import os
import requests

def send_sms(mobile_number, message):
    """
    Send SMS using Fast2SMS API - FREE SERVICE FOR INDIA
    """
    try:
        # Validate mobile number
        if not mobile_number or len(mobile_number) != 10:
            print(f"Invalid mobile number: {mobile_number}")
            return {'success': False, 'error': 'Invalid mobile number'}
        
        # Fast2SMS API - Free SMS service for India
        api_key = os.environ.get('FAST2SMS_API_KEY', '')
        
        if not api_key:
            # Fallback to console logging
            print(f"SMS to {mobile_number}: {message}")
            print("To send real SMS, set FAST2SMS_API_KEY environment variable")
            return {'success': True, 'message_id': 'console_log'}
        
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
        
        print(f"Sending SMS to {mobile_number} via Fast2SMS...")
        
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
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
            return {
                'success': False, 
                'error': response.text,
                'status_code': response.status_code,
                'method': 'fast2sms'
            }
            
    except Exception as e:
        print(f"ERROR: {str(e)}")
        return {'success': False, 'error': str(e)}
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
        
        print(f"Updated {utils_file} with real SMS implementation")
        
    except Exception as e:
        print(f"Error updating file: {str(e)}")
    
    print("\n" + "=" * 40)
    print("REAL SMS SETUP INSTRUCTIONS:")
    print("1. Get Fast2SMS API key:")
    print("   - Go to https://www.fast2sms.com/")
    print("   - Register for free account")
    print("   - Get API key")
    print("2. Set environment variable:")
    print("   - Windows: set FAST2SMS_API_KEY=your_api_key")
    print("   - Linux/Mac: export FAST2SMS_API_KEY=your_api_key")
    print("3. Restart Django server")
    print("4. Test blocking submission")
    print("\n📱 Mobile numbers to test:")
    print("   Owner: 8341590704")
    print("   Nominee: 7093211385")
    print("   Tahsildar: 9876543212")

if __name__ == '__main__':
    create_simple_real_sms()
