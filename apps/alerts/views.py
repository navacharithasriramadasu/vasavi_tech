"""
Alert and Notification Views for ILRS
Handles SMS, IVR, USSD communications for feature phone users
"""

import uuid
from datetime import datetime, timedelta
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    AlertTemplate, AlertLog, IVRSession, USSDSession,
    NotificationPreference, AlertQueue, DeliveryReport
)
from .serializers import (
    AlertTemplateSerializer, AlertLogSerializer, IVRSessionSerializer,
    USSDSessionSerializer, NotificationPreferenceSerializer,
    AlertQueueSerializer, DeliveryReportSerializer
)
from .services import AlertService, IVRService, USSDService
from .utils import send_sms, send_ivr_call, initiate_ussd_session


class AlertTemplateListCreateView(generics.ListCreateAPIView):
    """
    List and create alert templates
    """
    serializer_class = AlertTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'alert_type', 'template_language', 'is_active'
    ]
    search_fields = ['name', 'description']
    ordering = ['alert_type', 'name']
    
    def get_queryset(self):
        queryset = AlertTemplate.objects.filter(is_active=True)
        
        # Filter by language if specified
        language = self.request.query_params.get('language')
        if language:
            queryset = queryset.filter(template_language=language)
        
        return queryset
    
    def perform_create(self, serializer):
        """Create alert template with audit"""
        serializer.save(created_by=self.request.user)


class AlertTemplateDetailView(generics.RetrieveUpdateAPIView):
    """
    Retrieve, update alert template
    """
    serializer_class = AlertTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return AlertTemplate.objects.all()


class AlertLogListView(generics.ListAPIView):
    """
    List alert logs with filtering
    """
    serializer_class = AlertLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'alert_type', 'alert_category', 'delivery_status',
        'related_object_type'
    ]
    search_fields = ['recipient_mobile', 'subject', 'message_content']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """
        Filter based on user role
        """
        user = self.request.user
        queryset = AlertLog.objects.select_related('recipient', 'sent_by')
        
        # Regular users see only their own alerts
        if user.user_type in ['LAND_OWNER', 'NOMINEE']:
            queryset = queryset.filter(recipient=user)
        
        # Government officials see alerts in their jurisdiction
        elif user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            # For now, show all alerts - can be filtered by jurisdiction later
            pass
        
        # Admin and vigilance see all alerts
        elif user.user_type in ['ADMIN', 'VIGILANCE']:
            pass
        
        return queryset


class AlertLogDetailView(generics.RetrieveAPIView):
    """
    Retrieve alert log details
    """
    serializer_class = AlertLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        if user.user_type in ['LAND_OWNER', 'NOMINEE']:
            return AlertLog.objects.filter(recipient=user)
        
        return AlertLog.objects.all()


class IVRSessionListView(generics.ListAPIView):
    """
    List IVR sessions
    """
    serializer_class = IVRSessionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'ivr_flow_id', 'session_status', 'call_start_time'
    ]
    search_fields = ['session_id', 'mobile_number']
    ordering = ['-call_start_time']
    
    def get_queryset(self):
        """
        Filter based on user role
        """
        user = self.request.user
        queryset = IVRSession.objects.select_related('user')
        
        # Regular users see only their own sessions
        if user.user_type in ['LAND_OWNER', 'NOMINEE']:
            queryset = queryset.filter(user=user)
        
        # Government officials see sessions in their jurisdiction
        elif user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            # For now, show all sessions - can be filtered by jurisdiction later
            pass
        
        # Admin and vigilance see all sessions
        elif user.user_type in ['ADMIN', 'VIGILANCE']:
            pass
        
        return queryset


class IVRSessionDetailView(generics.RetrieveAPIView):
    """
    Retrieve IVR session details
    """
    serializer_class = IVRSessionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        if user.user_type in ['LAND_OWNER', 'NOMINEE']:
            return IVRSession.objects.filter(user=user)
        
        return IVRSession.objects.all()


class USSDSessionListView(generics.ListAPIView):
    """
    List USSD sessions
    """
    serializer_class = USSDSessionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'ussd_service_code', 'session_status', 'session_start_time'
    ]
    search_fields = ['session_id', 'mobile_number']
    ordering = ['-session_start_time']
    
    def get_queryset(self):
        """
        Filter based on user role
        """
        user = self.request.user
        queryset = USSDSession.objects.select_related('user')
        
        # Regular users see only their own sessions
        if user.user_type in ['LAND_OWNER', 'NOMINEE']:
            queryset = queryset.filter(user=user)
        
        # Government officials see sessions in their jurisdiction
        elif user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            # For now, show all sessions - can be filtered by jurisdiction later
            pass
        
        # Admin and vigilance see all sessions
        elif user.user_type in ['ADMIN', 'VIGILANCE']:
            pass
        
        return queryset


class USSDSessionDetailView(generics.RetrieveAPIView):
    """
    Retrieve USSD session details
    """
    serializer_class = USSDSessionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        if user.user_type in ['LAND_OWNER', 'NOMINEE']:
            return USSDSession.objects.filter(user=user)
        
        return USSDSession.objects.all()


class NotificationPreferenceView(generics.RetrieveUpdateAPIView):
    """
    View and update notification preferences
    """
    serializer_class = NotificationPreferenceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        preference, created = NotificationPreference.objects.get_or_create(
            user=self.request.user
        )
        return preference


class AlertQueueListView(generics.ListAPIView):
    """
    List alert queue (admin only)
    """
    serializer_class = AlertQueueSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'alert_type', 'priority', 'processing_status'
    ]
    ordering = ['priority', 'scheduled_at', 'created_at']
    
    def get_queryset(self):
        """
        Only admin and vigilance can view alert queue
        """
        user = self.request.user
        
        if user.user_type in ['ADMIN', 'VIGILANCE']:
            return AlertQueue.objects.select_related('recipient_user')
        
        return AlertQueue.objects.none()


class DeliveryReportListView(generics.ListAPIView):
    """
    List delivery reports (admin only)
    """
    serializer_class = DeliveryReportSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'gateway_name', 'delivery_status', 'report_timestamp'
    ]
    search_fields = ['gateway_message_id', 'gateway_response_id']
    ordering = ['-report_timestamp']
    
    def get_queryset(self):
        """
        Only admin and vigilance can view delivery reports
        """
        user = self.request.user
        
        if user.user_type in ['ADMIN', 'VIGILANCE']:
            return DeliveryReport.objects.select_related('alert_log')
        
        return DeliveryReport.objects.none()


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def send_custom_alert(request):
    """
    Send a custom alert to a user
    """
    recipient_mobile = request.data.get('recipient_mobile')
    alert_type = request.data.get('alert_type', 'SMS')
    message = request.data.get('message')
    alert_category = request.data.get('alert_category', 'SYSTEM_ALERT')
    
    if not recipient_mobile or not message:
        return Response(
            {'error': 'recipient_mobile and message are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Get recipient user
    from apps.authentication.models import User
    try:
        recipient = User.objects.get(mobile_number=recipient_mobile)
    except User.DoesNotExist:
        return Response(
            {'error': 'Recipient not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Check permissions
    user = request.user
    if user.user_type not in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN', 'VIGILANCE']:
        return Response(
            {'error': 'You do not have permission to send alerts'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Send alert
    try:
        alert_log = AlertService.send_alert(
            recipient=recipient,
            alert_type=alert_type,
            alert_category=alert_category,
            message=message,
            sent_by=user
        )
        
        return Response({
            'message': 'Alert sent successfully',
            'alert_id': str(alert_log.id)
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def ivr_webhook(request):
    """
    Webhook for IVR gateway callbacks
    """
    try:
        # Parse IVR webhook data
        session_id = request.data.get('session_id')
        event_type = request.data.get('event_type')  # 'start', 'input', 'end'
        dtmf_input = request.data.get('dtmf_input')
        mobile_number = request.data.get('mobile_number')
        
        if not session_id:
            return Response(
                {'error': 'session_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Process IVR event
        if event_type == 'start':
            IVRService.handle_session_start(session_id, mobile_number, request.data)
        elif event_type == 'input':
            IVRService.handle_dtmf_input(session_id, dtmf_input, request.data)
        elif event_type == 'end':
            IVRService.handle_session_end(session_id, request.data)
        
        return Response({'status': 'processed'}, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def ussd_webhook(request):
    """
    Webhook for USSD gateway callbacks
    """
    try:
        # Parse USSD webhook data
        session_id = request.data.get('session_id')
        mobile_number = request.data.get('mobile_number')
        user_input = request.data.get('input')
        service_code = request.data.get('service_code')
        
        if not session_id or not mobile_number:
            return Response(
                {'error': 'session_id and mobile_number are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Process USSD request
        response = USSDService.handle_ussd_request(
            session_id=session_id,
            mobile_number=mobile_number,
            user_input=user_input,
            service_code=service_code,
            request_data=request.data
        )
        
        return Response(response, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def delivery_report_webhook(request):
    """
    Webhook for delivery reports from gateways
    """
    try:
        # Parse delivery report data
        gateway_name = request.data.get('gateway_name')
        gateway_message_id = request.data.get('gateway_message_id')
        delivery_status = request.data.get('delivery_status')
        delivery_code = request.data.get('delivery_code')
        delivery_message = request.data.get('delivery_message')
        delivered_timestamp = request.data.get('delivered_timestamp')
        
        if not gateway_name or not gateway_message_id or not delivery_status:
            return Response(
                {'error': 'gateway_name, gateway_message_id, and delivery_status are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Process delivery report
        AlertService.process_delivery_report(
            gateway_name=gateway_name,
            gateway_message_id=gateway_message_id,
            delivery_status=delivery_status,
            delivery_code=delivery_code,
            delivery_message=delivery_message,
            delivered_timestamp=delivered_timestamp,
            raw_response=request.data
        )
        
        return Response({'status': 'processed'}, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def notification_statistics(request):
    """
    Get notification statistics for user's jurisdiction
    """
    user = request.user
    
    # Check permissions
    if user.user_type not in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN', 'VIGILANCE']:
        return Response(
            {'error': 'You do not have permission to view statistics'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    stats = AlertService.get_notification_statistics(user)
    
    return Response(stats)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def test_alert_system(request):
    """
    Test alert system (admin only)
    """
    user = request.user
    
    if user.user_type != 'ADMIN':
        return Response(
            {'error': 'Only admin can test alert system'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Test SMS
    test_mobile = request.data.get('mobile_number', user.mobile_number)
    test_message = f"ILRS Alert System Test - {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}"
    
    try:
        # Send test SMS
        sms_result = send_sms(test_mobile, test_message)
        
        # Send test IVR
        ivr_result = send_ivr_call(test_mobile, 'test_flow', {'message': test_message})
        
        return Response({
            'message': 'Alert system test completed',
            'sms_result': sms_result,
            'ivr_result': ivr_result
        })
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
