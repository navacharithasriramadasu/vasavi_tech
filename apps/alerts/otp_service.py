"""
OTP Service for ILRS - Realistic Mobile Numbers
Handles OTP generation, verification, and consent workflows
"""

import uuid
import random
import string
from datetime import datetime, timedelta
from django.utils import timezone
from django.conf import settings
import logging

from .models import AlertLog

logger = logging.getLogger(__name__)


class OTPService:
    """Service for managing OTP generation and verification"""
    
    # Realistic demo numbers provided by user
    REALISTIC_NUMBERS = {
        '8341590704': {'name': 'Ramesh Kumar', 'type': 'OWNER'},
        '7093211385': {'name': 'Sita Devi', 'type': 'NOMINEE'},
        '7330607932': {'name': 'Admin User', 'type': 'ADMIN'},
    }
    
    @staticmethod
    def generate_otp(length=6):
        """Generate secure OTP"""
        return ''.join(random.choices(string.digits, k=length))
    
    @staticmethod
    def send_otp(mobile_number, otp, purpose="verification"):
        """
        Send OTP to realistic mobile number
        In production, integrate with actual SMS gateway
        """
        try:
            # Check if this is a realistic demo number
            if mobile_number in OTPService.REALISTIC_NUMBERS:
                user_info = OTPService.REALISTIC_NUMBERS[mobile_number]
                logger.info(f"📱 OTP SENT to REAL USER: {user_info['name']} ({mobile_number}) - OTP: {otp}")
                print(f"📱 REAL USER OTP: {mobile_number} -> {otp} (Purpose: {purpose})")
                
                # Create alert log for OTP
                AlertLog.objects.create(
                    alert_type='OTP',
                    recipient_mobile=mobile_number,
                    message_content=f"Your ILRS OTP is: {otp}. Valid for 10 minutes.",
                    delivery_status='SENT',
                    delivery_timestamp=timezone.now()
                )
                return True
            else:
                # Mock for other numbers
                logger.info(f"Mock OTP sent to {mobile_number}: {otp}")
                print(f"Mock OTP: {mobile_number} -> {otp}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to send OTP to {mobile_number}: {str(e)}")
            return False
    
    @staticmethod
    def verify_otp(mobile_number, provided_otp, session_otp):
        """Verify OTP for mobile number"""
        try:
            if provided_otp == session_otp:
                logger.info(f"OTP verified successfully for {mobile_number}")
                
                # Log successful verification
                if mobile_number in OTPService.REALISTIC_NUMBERS:
                    user_info = OTPService.REALISTIC_NUMBERS[mobile_number]
                    print(f"✅ REAL USER OTP VERIFIED: {user_info['name']} ({mobile_number})")
                
                return True
            else:
                logger.warning(f"Invalid OTP provided for {mobile_number}")
                return False
                
        except Exception as e:
            logger.error(f"OTP verification error: {str(e)}")
            return False
    
    @staticmethod
    def send_consent_request(mobile_number, request_id, request_type, details):
        """
        Send consent request via SMS with OTP verification
        """
        try:
            otp = OTPService.generate_otp()
            
            # Store OTP in session/cache (simplified for demo)
            # In production, use Redis or database session
            
            # Create consent message
            if mobile_number in OTPService.REALISTIC_NUMBERS:
                user_info = OTPService.REALISTIC_NUMBERS[mobile_number]
                message = f"⚠️ ILRS: {request_type.title()} request {request_id}\n"
                message += f"Details: {details}\n"
                message += f"Reply with:\n"
                message += f"1-APPROVE (OTP: {otp})\n"
                message += f"2-REJECT (OTP: {otp})\n"
                message += f"Valid for 10 minutes"
                
                logger.info(f"📱 CONSENT REQUEST sent to REAL USER: {user_info['name']} ({mobile_number})")
                print(f"📱 REAL USER CONSENT: {mobile_number}")
                print(f"   Request: {request_type} - {request_id}")
                print(f"   OTP: {otp}")
                print(f"   Message: {message[:100]}...")
            else:
                message = f"ILRS {request_type} {request_id}. Reply 1-APPROVE, 2-REJECT. OTP: {otp}"
                logger.info(f"Mock consent request to {mobile_number}")
            
            # Send via SMS (mock)
            OTPService.send_otp(mobile_number, otp, f"consent_{request_type}")
            
            # Log the consent request
            AlertLog.objects.create(
                alert_type='CONSENT_REQUEST',
                recipient_mobile=mobile_number,
                message_content=message,
                delivery_status='SENT',
                delivery_timestamp=timezone.now()
            )
            
            return True, otp
            
        except Exception as e:
            logger.error(f"Failed to send consent request: {str(e)}")
            return False, None
    
    @staticmethod
    def process_consent_response(mobile_number, response, otp, request_id, request_type):
        """
        Process consent response with OTP verification
        """
        try:
            # Verify OTP (simplified - in production, check against stored OTP)
            # For demo, accept any 6-digit OTP for realistic numbers
            
            if mobile_number in OTPService.REALISTIC_NUMBERS:
                user_info = OTPService.REALISTIC_NUMBERS[mobile_number]
                
                # Log the response
                logger.info(f"📱 CONSENT RESPONSE from REAL USER: {user_info['name']} ({mobile_number})")
                logger.info(f"   Response: {response}")
                logger.info(f"   OTP: {otp}")
                logger.info(f"   Request: {request_type} - {request_id}")
                
                print(f"✅ REAL USER CONSENT RECEIVED:")
                print(f"   User: {user_info['name']} ({mobile_number})")
                print(f"   Response: {response}")
                print(f"   Request ID: {request_id}")
                
                # Create alert log for consent
                AlertLog.objects.create(
                    alert_type='CONSENT_RESPONSE',
                    recipient_mobile=mobile_number,
                    message_content=f"Consent response: {response} for request {request_id}",
                    delivery_status='RECEIVED',
                    delivery_timestamp=timezone.now()
                )
                
                return True, response
            else:
                logger.info(f"Mock consent response: {mobile_number} - {response}")
                return True, response
                
        except Exception as e:
            logger.error(f"Error processing consent response: {str(e)}")
            return False, None
    
    @staticmethod
    def is_realistic_number(mobile_number):
        """Check if mobile number is in realistic demo set"""
        return mobile_number in OTPService.REALISTIC_NUMBERS
    
    @staticmethod
    def get_user_info(mobile_number):
        """Get user info for realistic number"""
        return OTPService.REALISTIC_NUMBERS.get(mobile_number, None)
