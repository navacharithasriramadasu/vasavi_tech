"""
Simple login view without JWT for testing
"""

from django.contrib.auth import authenticate
from rest_framework import status, views as drf_views
from rest_framework.response import Response
from apps.authentication.models import User


class SimpleLoginView(drf_views.APIView):
    """
    Simple login without JWT tokens for testing
    """
    permission_classes = []  # Allow any
    
    def post(self, request, *args, **kwargs):
        try:
            data = request.data
            mobile_number = data.get('mobile_number')
            password = data.get('password')
            
            if not mobile_number or not password:
                return Response({
                    'error': 'Mobile number and password are required'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            user = authenticate(request, username=mobile_number, password=password)
            
            if user is not None:
                return Response({
                    'access': 'simple-token',
                    'refresh': 'simple-refresh',
                    'user_id': str(user.id),
                    'user_type': user.user_type,
                    'is_staff': user.is_staff,
                    'full_name': user.get_full_name(),
                    'message': 'Login successful'
                })
            else:
                return Response({
                    'error': 'Invalid mobile number or password'
                }, status=status.HTTP_401_UNAUTHORIZED)
                
        except Exception as e:
            return Response({
                'error': f'Login error: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
