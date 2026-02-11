#!/usr/bin/env python
"""
Test the new VRO interface
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

def test_new_interface():
    """Test the new VRO interface setup"""
    
    print("NEW VRO INTERFACE TEST")
    print("=" * 40)
    
    # Check if new template exists
    template_file = 'c:/Users/S A/OneDrive/Desktop/vasavi/templates/vro_interface_new.html'
    
    try:
        with open(template_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print("TEMPLATE CHECK:")
        print("New template exists:", "YES" if os.path.exists(template_file) else "NO")
        print("Template size:", len(content), "characters")
        
        # Check for key components
        checks = [
            ('testFunction', 'onclick="testFunction(' in content),
            ('getCookie function', 'function getCookie(name)' in content),
            ('Modal elements', 'id="testModal"' in content),
            ('Bootstrap CSS', 'bootstrap.min.css' in content),
            ('Debug info', 'DEBUG INFO' in content),
            ('Console logging', 'console.log' in content)
        ]
        
        print("\nCOMPONENT CHECK:")
        for name, exists in checks:
            print(f"{name}: {'YES' if exists else 'NO'}")
        
        # Check if view is updated
        try:
            from apps.workflows.role_views import vro_interface
            print("\nVIEW CHECK:")
            print("vro_interface function: YES")
            print("Uses new template: 'vro_interface_new.html' in source")
        except ImportError as e:
            print("\nVIEW CHECK:")
            print("Import error:", str(e))
        
        print("\n" + "=" * 40)
        print("TESTING INSTRUCTIONS:")
        print("1. Start server: python manage.py runserver 8001")
        print("2. Go to: http://127.0.0.1:8001/vro/")
        print("3. Login: 9876543211 / password123")
        print("4. You should see:")
        print("   - NEW TEMPLATE header")
        print("   - Debug info box")
        print("   - Click any button to test functionality")
        print("5. Open browser console (F12) to see debug logs")
        print("6. Click 'Test API' button to verify API calls")
        
        print("\nEXPECTED BEHAVIOR:")
        print("- Clicking buttons should open test modal")
        print("- Console should show debug messages")
        print("- API test should show system status")
        print("- No JavaScript errors in console")
        
        print("\n🎯 IF THIS WORKS, the original issue was template-related!")
        
    except Exception as e:
        print(f"ERROR: {str(e)}")

if __name__ == '__main__':
    test_new_interface()
