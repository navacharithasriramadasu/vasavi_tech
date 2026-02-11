#!/usr/bin/env python
"""
Simple template check without unicode
"""

import os

def check_template():
    """Check template for button functionality"""
    
    print("TEMPLATE CHECK")
    print("=" * 30)
    
    template_file = 'c:/Users/S A/OneDrive/Desktop/vasavi/templates/vro_interface.html'
    
    try:
        with open(template_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check button handlers
        print("BUTTON HANDLERS:")
        print("Digitization:", "YES" if 'onclick="openDigitizationModal()"' in content else "NO")
        print("Mutation:", "YES" if 'onclick="openMutationModal()"' in content else "NO")
        print("Blocking:", "YES" if 'onclick="openBlockingModal()"' in content else "NO")
        print("Sale:", "YES" if 'onclick="openSaleModal()"' in content else "NO")
        print("Inheritance:", "YES" if 'onclick="openInheritanceModal()"' in content else "NO")
        
        # Check modal functions
        print("\nMODAL FUNCTIONS:")
        print("openDigitizationModal:", "YES" if 'function openDigitizationModal()' in content else "NO")
        print("openMutationModal:", "YES" if 'function openMutationModal()' in content else "NO")
        print("openBlockingModal:", "YES" if 'function openBlockingModal()' in content else "NO")
        print("openSaleModal:", "YES" if 'function openSaleModal()' in content else "NO")
        print("openInheritanceModal:", "YES" if 'function openInheritanceModal()' in content else "NO")
        
        # Check modal elements
        print("\nMODAL ELEMENTS:")
        print("digitizationModal:", "YES" if 'id="digitizationModal"' in content else "NO")
        print("mutationModal:", "YES" if 'id="mutationModal"' in content else "NO")
        print("blockingModal:", "YES" if 'id="blockingModal"' in content else "NO")
        print("saleModal:", "YES" if 'id="saleModal"' in content else "NO")
        print("inheritanceModal:", "YES" if 'id="inheritanceModal"' in content else "NO")
        
        # Check getCookie function position
        print("\ngetCookie FUNCTION:")
        get_cookie_pos = content.find('function getCookie(name)')
        first_use = content.find('getCookie(\'csrftoken\')')
        
        if get_cookie_pos != -1 and first_use != -1:
            if get_cookie_pos < first_use:
                print("Position: BEFORE use (GOOD)")
            else:
                print("Position: AFTER use (BAD)")
                print(f"Defined at: {get_cookie_pos}")
                print(f"Used at: {first_use}")
        else:
            print("Status: NOT FOUND")
        
        # Check for JavaScript errors
        print("\nJAVASCRIPT ERRORS:")
        duplicate_braces = '});\n        }\n            }' in content
        print("Duplicate braces:", "YES" if duplicate_braces else "NO")
        
        get_cookie_count = content.count('function getCookie(name)')
        print("getCookie count:", get_cookie_count)
        
        print("\nTEMPLATE SIZE:", len(content), "characters")
        
    except Exception as e:
        print("ERROR:", str(e))

if __name__ == '__main__':
    check_template()
