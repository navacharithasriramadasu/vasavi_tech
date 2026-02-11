"""
Service classes for Alert operations
Handles SMS, IVR, USSD communications for feature phone users
Implements GLOBAL ALERT RULE: ANY ACCESS OR ACTION triggers alerts to BOTH owner and nominee
"""

import uuid
import json
import logging
from datetime import datetime, timedelta
from django.utils import timezone
from django.conf import settings
from django.db import transaction
from django.template import Context, Template

from .models import (
    AlertTemplate, AlertLog, IVRSession, USSDSession,
    NotificationPreference, AlertQueue, DeliveryReport
)
from .utils import send_sms, send_ivr_call, initiate_ussd_session
from apps.land_registry.models import LandParcel

logger = logging.getLogger(__name__)

class AlertService:
    """Service for managing alerts and notifications - GLOBAL ALERT RULE IMPLEMENTED"""
    
    @staticmethod
    def send_land_access_alert(land_record, accessed_by, action="accessed"):
        """
        GLOBAL ALERT RULE: Send alert to BOTH owner and nominee when land record is accessed
        NO SILENT ACCESS IS ALLOWED - This prevents collusion and secret data inspection
        """
        try:
            owner = land_record.owner
            nominee = land_record.nominee
            
            # Alert messages
            owner_message = f"ℹ️ Your land record (ULPID {land_record.ulpid}) was {action} by {accessed_by.get_full_name()}. This is for official processing only."
            nominee_message = f"ℹ️ Land record {land_record.ulpid} {action} by {accessed_by.get_full_name()}."
            
            # Send alerts to BOTH owner and nominee (MANDATORY)
            AlertService._send_sms(owner.mobile_number, owner_message)
            if nominee:
                AlertService._send_sms(nominee.mobile_number, nominee_message)
            
            # Log the alert
            logger.info(f"LAND ACCESS ALERT sent for ULPID {land_record.ulpid}: {action} by {accessed_by}")
            
        except Exception as e:
            logger.error(f"Failed to send land access alert: {str(e)}")
    
    @staticmethod
    def send_mutation_alert(land_record, initiated_by, mutation_id):
        """
        Send alert when mutation is initiated - CRITICAL FEATURE with dual consent
        """
        try:
            owner = land_record.owner
            nominee = land_record.nominee
            
            owner_message = f"⚠️ Mutation initiated on your land (ULPID {land_record.ulpid})\nOfficer: {initiated_by.get_full_name()}\nPress 1 to APPROVE\nPress 2 to REJECT"
            nominee_message = f"⚠️ Mutation initiated on land of {owner.get_full_name()}\nULPID {land_record.ulpid}\nPress 1 to APPROVE\nPress 2 to REJECT"
            
            # Send to BOTH owner and nominee
            AlertService._send_sms(owner.mobile_number, owner_message)
            if nominee:
                AlertService._send_sms(nominee.mobile_number, nominee_message)
            
            logger.info(f"MUTATION ALERT sent for ULPID {land_record.ulpid}, ID: {mutation_id}")
            
        except Exception as e:
            logger.error(f"Failed to send mutation alert: {str(e)}")
    
    @staticmethod
    def send_blocking_alert(land_record, initiated_by, reason):
        """
        Send alert when record blocking is proposed - ANTI-SILENT ABUSE FEATURE
        Sends alerts to Owner, Nominee, AND Tahsildar for approval workflow
        """
        try:
            owner = land_record.current_owner
            nominee = None
            
            # Try to get nominee from NomineeRelationship
            try:
                from apps.authentication.models import NomineeRelationship
                nominee_rel = NomineeRelationship.objects.filter(land_owner=owner).first()
                if nominee_rel:
                    nominee = nominee_rel.nominee
            except Exception as nominee_error:
                logger.error(f"Error finding nominee: {str(nominee_error)}")
            
            # Owner message with action options
            owner_message = f"🚫 Record blocking proposed on your land (ULPID {land_record.ulpid})\nOfficer: {initiated_by.get_full_name()}\nReason: {reason}\nPress 1 to ACKNOWLEDGE\nPress 2 to CONTEST"
            
            # Nominee message with action options
            nominee_message = f"🚫 Blocking proposed on land ULPID {land_record.ulpid}\nPress 1 to ACKNOWLEDGE\nPress 2 to CONTEST"
            
            # Tahsildar message for approval
            tahsildar_message = f"📋 APPROVAL REQUIRED: Land blocking proposed\nULPID: {land_record.ulpid}\nOfficer: {initiated_by.get_full_name()}\nReason: {reason}\nPlease review and approve/reject"
            
            # Send SMS alerts
            from .utils import send_sms
            send_sms(owner.mobile_number, owner_message)
            print(f"SMS sent to owner: {owner.mobile_number}")
            
            if nominee:
                send_sms(nominee.mobile_number, nominee_message)
                print(f"SMS sent to nominee: {nominee.mobile_number}")
            else:
                print("No nominee found for this land parcel")
            
            # Find and notify Tahsildar
            try:
                from apps.authentication.models import User
                from .utils import send_sms
                tahsildar_users = User.objects.filter(user_type='TAHSILDAR')
                for tahsildar in tahsildar_users:
                    send_sms(tahsildar.mobile_number, tahsildar_message)
                    logger.info(f"Tahsildar alert sent to {tahsildar.mobile_number}")
                    print(f"SMS sent to Tahsildar: {tahsildar.mobile_number}")
            except Exception as tahsildar_error:
                logger.error(f"Failed to notify Tahsildar: {str(tahsildar_error)}")
                print(f"Tahsildar notification error: {str(tahsildar_error)}")
            
            # Create web notifications for all parties
            try:
                from .models import AlertLog
                
                # Owner web notification
                AlertLog.objects.create(
                    recipient=owner,
                    alert_type='SMS',
                    alert_category='BLOCKING_REQUEST',
                    subject='Blocking Proposed',
                    message_content=f"Blocking proposed on your land ULPID {land_record.ulpid}",
                    recipient_mobile=owner.mobile_number,
                    delivery_status='SENT'
                )
                print(f"Web notification created for owner: {owner.mobile_number}")
                
                # Nominee web notification
                if nominee:
                    AlertLog.objects.create(
                        recipient=nominee,
                        alert_type='SMS',
                        alert_category='BLOCKING_REQUEST',
                        subject='Blocking Proposed',
                        message_content=f"Blocking proposed on land ULPID {land_record.ulpid}",
                        recipient_mobile=nominee.mobile_number,
                        delivery_status='SENT'
                    )
                    print(f"Web notification created for nominee: {nominee.mobile_number}")
                
                # Tahsildar web notifications
                for tahsildar in tahsildar_users:
                    AlertLog.objects.create(
                        recipient=tahsildar,
                        alert_type='SMS',
                        alert_category='BLOCKING_NOTICE',
                        subject='Approval Required',
                        message_content=f"Approval required for blocking ULPID {land_record.ulpid}",
                        recipient_mobile=tahsildar.mobile_number,
                        delivery_status='SENT'
                    )
                    print(f"Web notification created for Tahsildar: {tahsildar.mobile_number}")
                
            except Exception as web_error:
                logger.error(f"Failed to create web notifications: {str(web_error)}")
                print(f"Web notification error: {str(web_error)}")
            
            logger.info(f"BLOCKING ALERT sent for ULPID {land_record.ulpid} - Owner, Nominee, and Tahsildar notified")
            
        except Exception as e:
            logger.error(f"Failed to send blocking alert: {str(e)}")
    
    @staticmethod
    def send_digitization_alert(land_record, initiated_by):
        """
        Send alert when land digitization is initiated
        """
        try:
            owner = land_record.owner
            nominee = land_record.nominee
            
            message = f"Your land record is being digitized by {initiated_by.get_full_name()}.\nNo ownership change. For info only."
            
            # Send to BOTH owner and nominee
            AlertService._send_sms(owner.mobile_number, message)
            if nominee:
                AlertService._send_sms(nominee.mobile_number, message)
            
            logger.info(f"DIGITIZATION ALERT sent for ULPID {land_record.ulpid}")
            
        except Exception as e:
            logger.error(f"Failed to send digitization alert: {str(e)}")
    
    @staticmethod
    def send_sale_inheritance_alert(land_record, initiated_by, transaction_type):
        """
        Send alert for sale/inheritance transactions
        """
        try:
            owner = land_record.owner
            nominee = land_record.nominee
            
            message = f"{transaction_type} initiated on your land (ULPID {land_record.ulpid}) by {initiated_by.get_full_name()}."
            
            # Send to BOTH owner and nominee
            AlertService._send_sms(owner.mobile_number, message)
            if nominee:
                AlertService._send_sms(nominee.mobile_number, message)
            
            logger.info(f"SALE/INHERITANCE ALERT sent for ULPID {land_record.ulpid}")
            
        except Exception as e:
            logger.error(f"Failed to send sale/inheritance alert: {str(e)}")
    
    @staticmethod
    def send_alert(recipient, alert_type, alert_category, message, 
                   subject=None, sent_by=None, context_data=None, 
                   related_object_type=None, related_object_id=None):
        """
        Send alert to recipient - Enhanced with global alert rule enforcement
        """
        # Check user notification preferences
        try:
            preferences = recipient.notification_preferences
        except NotificationPreference.DoesNotExist:
            preferences = NotificationPreference.objects.create(user=recipient)
        
        # Check if alert type is enabled
        if not AlertService._is_alert_enabled(preferences, alert_type, alert_category):
            return None
        
        # Check quiet hours
        if not AlertService._is_within_allowed_hours(preferences):
            # Queue for later
            return AlertService._queue_alert(
                recipient=recipient,
                alert_type=alert_type,
                alert_category=alert_category,
                message=message,
                subject=subject,
                sent_by=sent_by,
                context_data=context_data,
                related_object_type=related_object_type,
                related_object_id=related_object_id,
                scheduled_at=AlertService._next_allowed_time(preferences)
            )
        
        # Send alert immediately
        return AlertService._send_alert_immediately(
            recipient=recipient,
            alert_type=alert_type,
            alert_category=alert_category,
            message=message,
            subject=subject,
            sent_by=sent_by,
            context_data=context_data,
            related_object_type=related_object_type,
            related_object_id=related_object_id
        )
    
    @staticmethod
    def _is_alert_enabled(preferences, alert_type, alert_category):
        """Check if alert type is enabled for user"""
        # Check channel preferences
        if alert_type == 'SMS' and not preferences.sms_enabled:
            return False
        elif alert_type == 'IVR' and not preferences.ivr_enabled:
            return False
        elif alert_type == 'USSD' and not preferences.ussd_enabled:
            return False
        elif alert_type == 'EMAIL' and not preferences.email_enabled:
            return False
        
        # Check category preferences
        if alert_category == 'MUTATION_REQUEST' and not preferences.mutation_alerts:
            return False
        elif alert_category == 'BLOCKING_REQUEST' and not preferences.blocking_alerts:
            return False
        elif alert_category == 'VERIFICATION_REQUIRED' and not preferences.verification_alerts:
            return False
        elif alert_category == 'SECURITY_ALERT' and not preferences.security_alerts:
            return False
        elif alert_category == 'SYSTEM_ALERT' and not preferences.system_alerts:
            return False
        
        return True
    
    @staticmethod
    def _is_within_allowed_hours(preferences):
        """Check if current time is within allowed hours"""
        now = timezone.now()
        
        # Check quiet hours
        if preferences.quiet_hours_start and preferences.quiet_hours_end:
            current_time = now.time()
            
            # Handle case where end time is next day
            if preferences.quiet_hours_end < preferences.quiet_hours_start:
                if current_time >= preferences.quiet_hours_start or current_time <= preferences.quiet_hours_end:
                    return False
            else:
                if preferences.quiet_hours_start <= current_time <= preferences.quiet_hours_end:
                    return False
        
        # Check weekend preferences
        if not preferences.weekend_alerts and now.weekday() >= 5:  # Saturday, Sunday
            return False
        
        return True
    
    @staticmethod
    def _next_allowed_time(preferences):
        """Calculate next allowed time for sending alerts"""
        now = timezone.now()
        
        # If quiet hours are set, calculate next time outside quiet hours
        if preferences.quiet_hours_start and preferences.quiet_hours_end:
            current_time = now.time()
            
            # If currently in quiet hours
            if (preferences.quiet_hours_end < preferences.quiet_hours_start and 
                (current_time >= preferences.quiet_hours_start or current_time <= preferences.quiet_hours_end)) or \
               (preferences.quiet_hours_start <= current_time <= preferences.quiet_hours_end):
                
                # Set to end of quiet hours today or next day
                next_time = now.replace(
                    hour=preferences.quiet_hours_end.hour,
                    minute=preferences.quiet_hours_end.minute,
                    second=0,
                    microsecond=0
                )
                
                if next_time <= now:
                    next_time += timedelta(days=1)
                
                return next_time
        
        # If weekend alerts are disabled and it's weekend
        if not preferences.weekend_alerts and now.weekday() >= 5:
            # Set to Monday 9 AM
            days_until_monday = 7 - now.weekday()
            next_time = now + timedelta(days=days_until_monday)
            next_time = next_time.replace(hour=9, minute=0, second=0, microsecond=0)
            return next_time
        
        return now + timedelta(minutes=1)
    
    @staticmethod
    def _queue_alert(recipient, alert_type, alert_category, message, 
                     subject=None, sent_by=None, context_data=None,
                     related_object_type=None, related_object_id=None,
                     scheduled_at=None):
        """Queue alert for later delivery"""
        return AlertQueue.objects.create(
            alert_type=alert_type,
            priority='NORMAL',
            recipient_mobile=recipient.mobile_number,
            recipient_user=recipient,
            message_content=message,
            template_variables=context_data or {},
            scheduled_at=scheduled_at,
            related_object_type=related_object_type,
            related_object_id=related_object_id
        )
    
    @staticmethod
    def _send_alert_immediately(recipient, alert_type, alert_category, message,
                              subject=None, sent_by=None, context_data=None,
                              related_object_type=None, related_object_id=None):
        """Send alert immediately"""
        # Create alert log
        alert_log = AlertLog.objects.create(
            recipient=recipient,
            recipient_mobile=recipient.mobile_number,
            alert_type=alert_type,
            alert_category=alert_category,
            subject=subject,
            message_content=message,
            context_data=context_data or {},
            related_object_type=related_object_type,
            related_object_id=related_object_id,
            sent_by=sent_by
        )
        
        # Send based on alert type
        if alert_type == 'SMS':
            AlertService._send_sms_alert(alert_log)
        elif alert_type == 'IVR':
            AlertService._send_ivr_alert(alert_log)
        elif alert_type == 'USSD':
            AlertService._send_ussd_alert(alert_log)
        elif alert_type == 'EMAIL':
            AlertService._send_email_alert(alert_log)
        
        return alert_log
    
    @staticmethod
    def _send_sms_alert(alert_log):
        """Send SMS alert to realistic mobile numbers"""
        try:
            result = send_sms(alert_log.recipient_mobile, alert_log.message_content)
            
            # For testing with the 3 realistic numbers provided by user:
            # Owner: 8341590704 (Ramesh Kumar)
            # Nominee: 7093211385 (Sita Devi)  
            # Admin: 7330607932 (Admin User)
            test_numbers = ['8341590704', '7093211385', '7330607932']
            if alert_log.recipient_mobile in test_numbers:
                print(f"📱 REAL USER ALERT to {alert_log.recipient_mobile}: {alert_log.message_content}")
            
            if result['success']:
                alert_log.delivery_status = 'SENT'
                alert_log.gateway_message_id = result.get('message_id')
                alert_log.delivery_timestamp = timezone.now()
            else:
                alert_log.delivery_status = 'FAILED'
                alert_log.gateway_response = result.get('error')
            
            alert_log.save()
            
        except Exception as e:
            alert_log.delivery_status = 'FAILED'
            alert_log.gateway_response = str(e)
            alert_log.save()
    
    @staticmethod
    def _send_ivr_alert(alert_log):
        """Send IVR alert"""
        try:
            # For IVR, we initiate a call
            result = send_ivr_call(
                alert_log.recipient_mobile,
                'general_alert',
                {'message': alert_log.message_content}
            )
            
            if result['success']:
                alert_log.delivery_status = 'SENT'
                alert_log.gateway_message_id = result.get('call_id')
                alert_log.delivery_timestamp = timezone.now()
            else:
                alert_log.delivery_status = 'FAILED'
                alert_log.gateway_response = result.get('error')
            
            alert_log.save()
            
        except Exception as e:
            alert_log.delivery_status = 'FAILED'
            alert_log.gateway_response = str(e)
            alert_log.save()
    
    @staticmethod
    def _send_ussd_alert(alert_log):
        """Send USSD alert"""
        try:
            # For USSD, we initiate a session
            result = initiate_ussd_session(
                alert_log.recipient_mobile,
                '*123#',  # Default USSD code
                'alert_menu'
            )
            
            if result['success']:
                alert_log.delivery_status = 'SENT'
                alert_log.gateway_message_id = result.get('session_id')
                alert_log.delivery_timestamp = timezone.now()
            else:
                alert_log.delivery_status = 'FAILED'
                alert_log.gateway_response = result.get('error')
            
            alert_log.save()
            
        except Exception as e:
            alert_log.delivery_status = 'FAILED'
            alert_log.gateway_response = str(e)
            alert_log.save()
    
    @staticmethod
    def _send_email_alert(alert_log):
        """Send email alert"""
        # Mock email implementation
        alert_log.delivery_status = 'SENT'
        alert_log.delivery_timestamp = timezone.now()
        alert_log.save()
    
    @staticmethod
    def process_alert_queue():
        """Process queued alerts"""
        now = timezone.now()
        
        # Get alerts ready to be sent
        queued_alerts = AlertQueue.objects.filter(
            processing_status='QUEUED',
            scheduled_at__lte=now
        ).order_by('priority', 'scheduled_at', 'created_at')[:50]  # Process 50 at a time
        
        for alert in queued_alerts:
            try:
                alert.processing_status = 'PROCESSING'
                alert.save()
                
                # Send alert
                AlertService._send_alert_immediately(
                    recipient=alert.recipient_user,
                    alert_type=alert.alert_type,
                    alert_category='SYSTEM_ALERT',  # Default category
                    message=alert.message_content,
                    context_data=alert.template_variables,
                    related_object_type=alert.related_object_type,
                    related_object_id=alert.related_object_id
                )
                
                alert.processing_status = 'SENT'
                alert.save()
                
            except Exception as e:
                alert.processing_status = 'FAILED'
                alert.last_error = str(e)
                alert.attempt_count += 1
                
                # Schedule retry if under max attempts
                if alert.attempt_count < alert.max_attempts:
                    alert.next_attempt_at = now + timedelta(minutes=5 * alert.attempt_count)
                    alert.processing_status = 'QUEUED'
                
                alert.save()
    
    @staticmethod
    def process_delivery_report(gateway_name, gateway_message_id, delivery_status,
                              delivery_code=None, delivery_message=None,
                              delivered_timestamp=None, raw_response=None):
        """Process delivery report from gateway"""
        # Find the alert log
        try:
            alert_log = AlertLog.objects.get(
                gateway_message_id=gateway_message_id
            )
        except AlertLog.DoesNotExist:
            # Create delivery report without associated alert log
            DeliveryReport.objects.create(
                gateway_name=gateway_name,
                gateway_message_id=gateway_message_id,
                delivery_status=delivery_status,
                delivery_code=delivery_code,
                delivery_message=delivery_message,
                delivered_timestamp=delivered_timestamp,
                raw_response=raw_response or {}
            )
            return
        
        # Update alert log
        alert_log.delivery_status = delivery_status
        if delivered_timestamp:
            alert_log.delivery_timestamp = delivered_timestamp
        
        alert_log.save()
        
        # Create delivery report
        DeliveryReport.objects.create(
            gateway_name=gateway_name,
            gateway_message_id=gateway_message_id,
            delivery_status=delivery_status,
            delivery_code=delivery_code,
            delivery_message=delivery_message,
            sent_timestamp=alert_log.created_at,
            delivered_timestamp=delivered_timestamp,
            alert_log=alert_log,
            raw_response=raw_response or {}
        )
    
    @staticmethod
    def get_notification_statistics(user):
        """Get notification statistics for user's jurisdiction"""
        queryset = AlertLog.objects.all()
        
        # Filter by jurisdiction if needed
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            # For now, return all stats - can be filtered by jurisdiction later
            pass
        elif user.user_type in ['LAND_OWNER', 'NOMINEE']:
            queryset = queryset.filter(recipient=user)
        elif user.user_type not in ['ADMIN', 'VIGILANCE']:
            return {}
        
        total_alerts = queryset.count()
        
        # Alerts by type
        alerts_by_type = {}
        for alert_type in ['SMS', 'IVR', 'USSD', 'EMAIL']:
            alerts_by_type[alert_type] = queryset.filter(alert_type=alert_type).count()
        
        # Alerts by status
        alerts_by_status = {}
        for status in ['SENT', 'DELIVERED', 'FAILED', 'PENDING']:
            alerts_by_status[status] = queryset.filter(delivery_status=status).count()
        
        # Calculate delivery rate
        delivered_count = alerts_by_status.get('DELIVERED', 0)
        delivery_rate = (delivered_count / total_alerts * 100) if total_alerts > 0 else 0
        
        # Average delivery time (mock calculation)
        average_delivery_time = 2.5  # Mock value in minutes
        
        # Failed alerts
        failed_alerts = alerts_by_status.get('FAILED', 0)
        
        # Queued alerts
        queued_alerts = AlertQueue.objects.filter(processing_status='QUEUED').count()
        
        return {
            'total_alerts': total_alerts,
            'alerts_by_type': alerts_by_type,
            'alerts_by_status': alerts_by_status,
            'delivery_rate': round(delivery_rate, 2),
            'average_delivery_time': average_delivery_time,
            'failed_alerts': failed_alerts,
            'queued_alerts': queued_alerts
        }


class IVRService:
    """Service for IVR operations"""
    
    @staticmethod
    def handle_session_start(session_id, mobile_number, request_data):
        """Handle IVR session start"""
        try:
            # Find or create user
            from apps.authentication.models import User
            user = User.objects.filter(mobile_number=mobile_number).first()
            
            if not user:
                # Create anonymous session
                IVRSession.objects.create(
                    session_id=session_id,
                    user=None,
                    mobile_number=mobile_number,
                    ivr_flow_id='unknown',
                    call_start_time=timezone.now(),
                    session_status='ACTIVE',
                    gateway_session_id=request_data.get('gateway_session_id'),
                    gateway_response=request_data
                )
                return
            
            # Create session for known user
            session = IVRSession.objects.create(
                session_id=session_id,
                user=user,
                mobile_number=mobile_number,
                ivr_flow_id='main_menu',
                call_start_time=timezone.now(),
                session_status='ACTIVE',
                gateway_session_id=request_data.get('gateway_session_id'),
                gateway_response=request_data
            )
            
            # Send welcome message
            IVRService._send_welcome_message(session)
            
        except Exception as e:
            print(f"Error handling IVR session start: {e}")
    
    @staticmethod
    def handle_dtmf_input(session_id, dtmf_input, request_data):
        """Handle DTMF input from IVR"""
        try:
            session = IVRSession.objects.get(session_id=session_id)
            
            # Add input to session
            session.dtmf_inputs.append(dtmf_input)
            session.save()
            
            # Process input based on current step
            IVRService._process_dtmf_input(session, dtmf_input)
            
        except IVRSession.DoesNotExist:
            print(f"IVR session not found: {session_id}")
        except Exception as e:
            print(f"Error handling DTMF input: {e}")
    
    @staticmethod
    def handle_session_end(session_id, request_data):
        """Handle IVR session end"""
        try:
            session = IVRSession.objects.get(session_id=session_id)
            
            session.session_status = 'COMPLETED'
            session.call_end_time = timezone.now()
            
            # Calculate call duration
            if session.call_start_time and session.call_end_time:
                duration = session.call_end_time - session.call_start_time
                session.call_duration = int(duration.total_seconds())
            
            session.gateway_response.update(request_data)
            session.save()
            
        except IVRSession.DoesNotExist:
            print(f"IVR session not found: {session_id}")
        except Exception as e:
            print(f"Error handling IVR session end: {e}")
    
    @staticmethod
    def _send_welcome_message(session):
        """Send welcome message for IVR"""
        # Mock implementation - would integrate with IVR gateway
        welcome_message = "Welcome to ILRS. Press 1 for mutation status, 2 for land details, 3 to speak with officer."
        print(f"IVR Welcome to {session.mobile_number}: {welcome_message}")
    
    @staticmethod
    def _process_dtmf_input(session, dtmf_input):
        """Process DTMF input based on current step"""
        current_step = session.current_step
        
        if current_step == 'START':
            if dtmf_input == '1':
                session.current_step = 'MUTATION_STATUS'
                # Send mutation status prompt
            elif dtmf_input == '2':
                session.current_step = 'LAND_DETAILS'
                # Send land details prompt
            elif dtmf_input == '3':
                session.current_step = 'OFFICER_CONNECT'
                # Connect to officer
        
        session.save()


class USSDService:
    """Service for USSD operations"""
    
    @staticmethod
    def handle_ussd_request(session_id, mobile_number, user_input, 
                           service_code, request_data):
        """Handle USSD request"""
        try:
            # Find or create user
            from apps.authentication.models import User
            user = User.objects.filter(mobile_number=mobile_number).first()
            
            # Get or create session
            session, created = USSDSession.objects.get_or_create(
                session_id=session_id,
                defaults={
                    user: user,
                    mobile_number: mobile_number,
                    ussd_service_code: service_code,
                    session_start_time: timezone.now(),
                    last_activity_time: timezone.now(),
                    session_status: 'ACTIVE'
                }
            )
            
            if not created:
                # Update existing session
                session.last_activity_time = timezone.now()
                session.user_inputs.append(user_input)
                session.save()
            
            # Process request
            response = USSDService._process_ussd_request(session, user_input)
            
            return response
            
        except Exception as e:
            print(f"Error handling USSD request: {e}")
            return "CON System error. Please try again later."
    
    @staticmethod
    def _process_ussd_request(session, user_input):
        """Process USSD request based on current menu"""
        current_menu = session.current_menu
        
        if current_menu == 'MAIN':
            if user_input == '1':
                session.current_menu = 'MUTATION_STATUS'
                session.menu_history.append('MAIN')
                return "CON Enter mutation number:"
            elif user_input == '2':
                session.current_menu = 'LAND_DETAILS'
                session.menu_history.append('MAIN')
                return "CON Enter ULPID:"
            elif user_input == '3':
                session.current_menu = 'CONSENT'
                session.menu_history.append('MAIN')
                return "CON 1. Consent to mutation\n2. Reject mutation\n3. Back"
            else:
                return "CON Invalid option. Try again:\n1. Mutation Status\n2. Land Details\n3. Consent"
        
        elif current_menu == 'MUTATION_STATUS':
            # Process mutation number lookup
            return "CON Mutation MT2024010001: Status - Pending owner consent"
        
        elif current_menu == 'LAND_DETAILS':
            # Process ULPID lookup
            return "CON Land AP-VIZ-001-01-123-456-ABC12345: Owner - John Doe, Area - 1000 sqm"
        
        elif current_menu == 'CONSENT':
            if user_input == '1':
                session.final_action = 'CONSENT_MUTATION'
                return "END Thank you. Your consent has been recorded."
            elif user_input == '2':
                session.final_action = 'REJECT_MUTATION'
                return "END Thank you. Your rejection has been recorded."
            elif user_input == '3':
                session.current_menu = 'MAIN'
                return "CON 1. Mutation Status\n2. Land Details\n3. Consent"
        
        session.save()
        return "CON Thank you for using ILRS USSD service."
