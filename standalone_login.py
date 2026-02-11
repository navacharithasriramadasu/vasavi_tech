#!/usr/bin/env python
"""
STANDALONE LOGIN SERVER - Bypass Django completely
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import urllib.parse
from django.contrib.auth import authenticate
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ilrs.settings')
django.setup()

class LoginHandler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        """Handle preflight requests"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_POST(self):
        """Handle POST requests"""
        if self.path == '/api/standalone-login':
            # Handle login
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                mobile_number = data.get('mobile_number')
                password = data.get('password')
                
                print(f"Login attempt: {mobile_number}")
                
                if not mobile_number or not password:
                    response = {'error': 'Mobile number and password are required'}
                    status = 400
                else:
                    user = authenticate(username=mobile_number, password=password)
                    
                    if user:
                        print(f"Login successful: {user.get_full_name()}")
                        response = {
                            'access': 'standalone-token',
                            'refresh': 'standalone-refresh',
                            'user_id': str(user.id),
                            'user_type': user.user_type,
                            'is_staff': user.is_staff,
                            'full_name': user.get_full_name(),
                            'message': 'Login successful'
                        }
                        status = 200
                    else:
                        print(f"Login failed for: {mobile_number}")
                        response = {'error': 'Invalid mobile number or password'}
                        status = 401
                
                # Send response
                self.send_response(status)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps(response).encode('utf-8'))
                
            except Exception as e:
                print(f"Error: {str(e)}")
                self.send_response(500)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({'error': f'Server error: {str(e)}'}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

def run_standalone_server():
    """Run standalone login server"""
    server = HTTPServer(('127.0.0.1', 8002), LoginHandler)
    print("🚀 STANDALONE LOGIN SERVER RUNNING")
    print("📍 URL: http://127.0.0.1:8002/api/standalone-login")
    print("👤 Test with: Mobile: 8341590704, Password: password123")
    print("🛑 Stop with Ctrl+C")
    server.serve_forever()

if __name__ == '__main__':
    run_standalone_server()
