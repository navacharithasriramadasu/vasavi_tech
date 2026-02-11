#!/usr/bin/env python
"""
Debug script to test login POST functionality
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
from django.contrib.auth import get_user_model

def test_login_post():
    """Test the LoginView POST request"""
    factory = RequestFactory()
    
    # Test POST request
    request = factory.post('/api/auth/login/', {
        'mobile_number': '9876543210',
        'password': 'password123'
    }, content_type='application/json')
    
    # Add session middleware attributes
    from django.contrib.sessions.middleware import SessionMiddleware
    middleware = SessionMiddleware(lambda x: x)
    middleware.process_request(request)
    request.session.save()
    
    view = LoginView()
    
    try:
        response = view.post(request)
        print(f"POST request status: {response.status_code}")
        if hasattr(response, 'content'):
            content = response.content.decode('utf-8')
            print(f"Response content: {content}")
        else:
            print(f"Response type: {type(response)}")
            print(f"Response: {response}")
    except Exception as e:
        print(f"Error in POST request: {e}")
        import traceback
        traceback.print_exc()

def test_user_exists():
    """Test if demo user exists"""
    User = get_user_model()
    try:
        user = User.objects.get(mobile_number='9876543210')
        print(f"Demo user found: {user}")
        print(f"User type: {user.user_type}")
        print(f"Is active: {user.is_active}")
        return True
    except User.DoesNotExist:
        print("Demo user not found!")
        return False
    except Exception as e:
        print(f"Error checking user: {e}")
        return False

if __name__ == '__main__':
    print("=== Testing Demo User ===")
    test_user_exists()
    
    print("\n=== Testing Login POST ===")
    test_login_post()
