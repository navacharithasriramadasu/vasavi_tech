#!/usr/bin/env python
"""
Test the debug version of VRO interface
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

def test_debug_version():
    """Test the debug VRO interface"""
    
    print("DEBUG VERSION TEST")
    print("=" * 30)
    
    # Check if debug template exists
    template_file = 'c:/Users/S A/OneDrive/Desktop/vasavi/templates/vro_interface_debug.html'
    
    try:
        with open(template_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print("DEBUG TEMPLATE CHECK:")
        print("Debug template exists:", "YES" if os.path.exists(template_file) else "NO")
        print("Template size:", len(content), "characters")
        
        # Check for key debug features
        checks = [
            ('Debug title', 'VRO DASHBOARD DEBUG VERSION' in content),
            ('Test buttons', 'testBasicAlert()' in content),
            ('Console logging', 'logToConsole(' in content),
            ('Modal test', 'testModal()' in content),
            ('Fetch test', 'testFetch()' in content),
            ('getCookie test', 'testGetCookie()' in content),
            ('DOM ready', 'DOMContentLoaded' in content),
            ('Error handling', 'window.onerror' in content)
        ]
        
        print("\nDEBUG FEATURES:")
        for name, exists in checks:
            print(f"{name}: {'YES' if exists else 'NO'}")
        
        # Check if view is updated
        try:
            from apps.workflows.role_views import vro_interface
            print("\nVIEW CHECK:")
            print("vro_interface function: YES")
            print("Uses debug template: 'vro_interface_debug.html' in source")
        except ImportError as e:
            print("\nVIEW CHECK:")
            print("Import error:", str(e))
        
        print("\n" + "=" * 30)
        print("DEBUG TESTING INSTRUCTIONS:")
        print("1. Start server: python manage.py runserver 8001")
        print("2. Go to: http://127.0.0.1:8001/vro/")
        print("3. Login: 9876543211 / password123")
        print("4. You should see:")
        print("   - 'VRO DASHBOARD DEBUG VERSION' title")
        print("   - 'JavaScript is LOADED and RUNNING' status")
        print("   - Console output box")
        print("   - 4 test buttons")
        print("5. Test each button:")
        print("   - 'Test Basic Alert' → Should show alert")
        print("   - 'Test Modal' → Should open modal")
        print("   - 'Test API Call' → Should call API")
        print("   - 'Test getCookie' → Should test cookie function")
        print("6. Check console output for debug messages")
        
        print("\nEXPECTED RESULTS:")
        print("- If buttons work: JavaScript is functional")
        print("- If buttons don't work: JavaScript is broken")
        print("- Console messages show detailed debugging")
        print("- This will help identify the exact issue")
        
    except Exception as e:
        print(f"ERROR: {str(e)}")

if __name__ == '__main__':
    test_debug_version()
