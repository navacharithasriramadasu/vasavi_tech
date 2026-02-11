#!/usr/bin/env python
"""
Test blocking submission API endpoint
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

import requests
import json

def test_blocking_submission():
    """Test blocking submission API endpoint"""
    
    print("TESTING BLOCKING SUBMISSION")
    print("=" * 40)
    
    # Test data
    test_data = {
        'ulpid': 'TS-2023-RR-CHV-001-001',
        'blocking_reason': 'DISPUTE',
        'written_justification': 'Test blocking for verification purposes',
        'legal_reference_number': 'TEST-001'
    }
    
    url = "http://127.0.0.1:8001/api/workflows/blocking/"
    
    try:
        print(f"Testing URL: {url}")
        print(f"Test data: {test_data}")
        
        # First test without authentication (should fail)
        response = requests.post(url, data=test_data, timeout=10)
        print(f"\nWithout auth - Status: {response.status_code}")
        print(f"Response: {response.text[:200]}...")
        
        # Test with authentication (simulate VRO login)
        # Note: This would require CSRF token and session, but let's test the endpoint structure
        
    except requests.exceptions.ConnectionError:
        print("Connection Error - Server might not be running")
        print("Please make sure Django server is running on http://127.0.0.1:8001")
    except Exception as e:
        print(f"Error: {str(e)}")
    
    print("\nTo test manually:")
    print("1. Start Django server: python manage.py runserver 8001")
    print("2. Login as VRO: 9876543211 / password123")
    print("3. Go to: http://127.0.0.1:8001/vro/")
    print("4. Click 'New Blocking' and submit with ULPID: TS-2023-RR-CHV-001-001")
    print("5. Check console for detailed error messages")

if __name__ == '__main__':
    test_blocking_submission()
