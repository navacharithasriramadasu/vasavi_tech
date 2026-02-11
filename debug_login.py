#!/usr/bin/env python
"""
Debug script to test login functionality
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from apps.authentication.views import LoginView
from django.test import RequestFactory

def test_login_view():
    """Test the LoginView directly"""
    factory = RequestFactory()
    
    # Test GET request
    request = factory.get('/login/')
    view = LoginView()
    
    try:
        response = view.get(request)
        print(f"GET request status: {response.status_code}")
        if hasattr(response, 'content'):
            print(f"Response content type: {type(response.content)}")
            if isinstance(response.content, bytes):
                content = response.content.decode('utf-8')
                print(f"Response preview: {content[:200]}...")
        else:
            print(f"Response type: {type(response)}")
            print(f"Response: {response}")
    except Exception as e:
        print(f"Error in GET request: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_login_view()
