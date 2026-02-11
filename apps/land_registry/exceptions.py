"""
Custom exception handlers for ILRS
"""

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Custom exception handler for ILRS
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)

    # Add custom error handling
    if response is not None:
        custom_response_data = {
            'error': True,
            'message': response.data.get('detail', str(exc)),
            'status_code': response.status_code,
            'timestamp': context['request'].META.get('HTTP_X_REQUEST_TIME', ''),
            'path': context['request'].path,
            'method': context['request'].method,
        }
        
        # Add specific error details for different types
        if hasattr(exc, 'get_codes'):
            custom_response_data['error_codes'] = exc.get_codes()
        
        if hasattr(exc, 'error_code'):
            custom_response_data['ilrs_error_code'] = exc.error_code
        
        # Log the error for audit purposes
        logger.error(f"ILRS Error: {exc} - Path: {context['request'].path} - User: {getattr(context['request'].user, 'id', 'Anonymous')}")
        
        response.data = custom_response_data

    return response


class ILSRException(Exception):
    """Base exception for ILRS"""
    def __init__(self, message, error_code=None):
        self.message = message
        self.error_code = error_code
        super().__init__(message)


class ConsentException(ILSRException):
    """Exception for consent-related errors"""
    pass


class MutationException(ILSRException):
    """Exception for mutation-related errors"""
    pass


class BlockingException(ILSRException):
    """Exception for blocking-related errors"""
    pass


class DocumentVerificationException(ILSRException):
    """Exception for document verification errors"""
    pass


class AIServiceException(ILSRException):
    """Exception for AI service errors"""
    pass


class AuditLogException(ILSRException):
    """Exception for audit logging errors"""
    pass


class JurisdictionException(ILSRException):
    """Exception for jurisdiction violations"""
    pass


class PermissionDeniedException(ILSRException):
    """Exception for permission violations"""
    pass
