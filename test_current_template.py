#!/usr/bin/env python
"""
Test current template state to identify issues
"""

import os

def test_current_template():
    """Check current template for button functionality"""
    
    print("CURRENT TEMPLATE ANALYSIS")
    print("=" * 50)
    
    template_file = 'c:/Users/S A/OneDrive/Desktop/vasavi/templates/vro_interface.html'
    
    try:
        with open(template_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print("CHECKING BUTTON HANDLERS:")
        
        # Check if button onclick handlers exist
        digitization_button = 'onclick="openDigitizationModal()"' in content
        mutation_button = 'onclick="openMutationModal()"' in content
        blocking_button = 'onclick="openBlockingModal()"' in content
        sale_button = 'onclick="openSaleModal()"' in content
        inheritance_button = 'onclick="openInheritanceModal()"' in content
        
        print(f"Digitization button handler: {'✅' if digitization_button else '❌'}")
        print(f"Mutation button handler: {'✅' if mutation_button else '❌'}")
        print(f"Blocking button handler: {'✅' if blocking_button else '❌'}")
        print(f"Sale button handler: {'✅' if sale_button else '❌'}")
        print(f"Inheritance button handler: {'✅' if inheritance_button else '❌'}")
        
        print("\nCHECKING MODAL FUNCTIONS:")
        
        # Check if modal functions exist
        open_digitization_func = 'function openDigitizationModal()' in content
        open_mutation_func = 'function openMutationModal()' in content
        open_blocking_func = 'function openBlockingModal()' in content
        open_sale_func = 'function openSaleModal()' in content
        open_inheritance_func = 'function openInheritanceModal()' in content
        
        print(f"openDigitizationModal function: {'✅' if open_digitization_func else '❌'}")
        print(f"openMutationModal function: {'✅' if open_mutation_func else '❌'}")
        print(f"openBlockingModal function: {'✅' if open_blocking_func else '❌'}")
        print(f"openSaleModal function: {'✅' if open_sale_func else '❌'}")
        print(f"openInheritanceModal function: {'✅' if open_inheritance_func else '❌'}")
        
        print("\nCHECKING MODAL ELEMENTS:")
        
        # Check if modal elements exist
        digitization_modal = 'id="digitizationModal"' in content
        mutation_modal = 'id="mutationModal"' in content
        blocking_modal = 'id="blockingModal"' in content
        sale_modal = 'id="saleModal"' in content
        inheritance_modal = 'id="inheritanceModal"' in content
        
        print(f"digitizationModal element: {'✅' if digitization_modal else '❌'}")
        print(f"mutationModal element: {'✅' if mutation_modal else '❌'}")
        print(f"blockingModal element: {'✅' if blocking_modal else '❌'}")
        print(f"saleModal element: {'✅' if sale_modal else '❌'}")
        print(f"inheritanceModal element: {'✅' if inheritance_modal else '❌'}")
        
        print("\nCHECKING getCookie FUNCTION:")
        
        # Check getCookie function position
        get_cookie_pos = content.find('function getCookie(name)')
        first_get_cookie_use = content.find('getCookie(\'csrftoken\')')
        
        if get_cookie_pos != -1 and first_get_cookie_use != -1:
            if get_cookie_pos < first_get_cookie_use:
                print("✅ getCookie function defined before use")
            else:
                print("❌ getCookie function defined AFTER use (PROBLEM!)")
                print(f"   getCookie defined at position: {get_cookie_pos}")
                print(f"   getCookie first used at position: {first_get_cookie_use}")
        else:
            print("❌ getCookie function or usage not found")
        
        print("\nCHECKING FOR JAVASCRIPT ERRORS:")
        
        # Check for common JavaScript errors
        if '});\n        }\n            }' in content:
            print("❌ Duplicate closing braces found")
        else:
            print("✅ No duplicate closing braces")
        
        # Count getCookie functions
        get_cookie_count = content.count('function getCookie(name)')
        if get_cookie_count == 1:
            print("✅ Only one getCookie function")
        else:
            print(f"❌ Found {get_cookie_count} getCookie functions")
        
        print("\nTEMPLATE SIZE:", len(content), "characters")
        
        # Show first few lines of JavaScript section
        print("\nJAVASCRIPT SECTION START:")
        js_start = content.find('<script>')
        if js_start != -1:
            js_section = content[js_start:js_start+500]
            print(js_section[:300])
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == '__main__':
    test_current_template()
