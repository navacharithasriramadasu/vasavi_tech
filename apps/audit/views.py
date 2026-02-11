"""
Audit Logging Views for ILRS
Immutable audit logs with comprehensive filtering and search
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

from .models import AuditLogManager
from .serializers import AuditLogSerializer
from .permissions import CanViewAuditLogs


class AuditLogListView(generics.ListAPIView):
    """
    List audit logs with comprehensive filtering
    """
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated, CanViewAuditLogs]
    filter_backends = [DjangoFilterBackend]
    
    def get_queryset(self):
        """
        Filter based on user role and permissions
        """
        user = self.request.user
        
        # Apply query parameters
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        action_type = self.request.query_params.get('action_type')
        resource_type = self.request.query_params.get('resource_type')
        log_level = self.request.query_params.get('log_level')
        limit = int(self.request.query_params.get('limit', 100))
        
        # Get base queryset
        if user.user_type in ['ADMIN', 'VIGILANCE']:
            # Admin and vigilance can see all logs
            queryset = AuditLogManager.get_audit_logs(
                start_date=start_date,
                end_date=end_date,
                action_type=action_type,
                resource_type=resource_type,
                log_level=log_level,
                limit=limit
            )
        elif user.user_type in ['RDO', 'TAHSILDAR']:
            # Officials can see logs in their jurisdiction
            queryset = AuditLogManager.get_audit_logs(
                user=user,
                start_date=start_date,
                end_date=end_date,
                action_type=action_type,
                resource_type=resource_type,
                log_level=log_level,
                limit=limit
            )
        elif user.user_type in ['LAND_OWNER', 'NOMINEE']:
            # Land owners and nominees can only see their own logs
            queryset = AuditLogManager.get_audit_logs(
                user=user,
                start_date=start_date,
                end_date=end_date,
                action_type=action_type,
                resource_type=resource_type,
                log_level=log_level,
                limit=limit
            )
        else:
            # VROs have limited access
            queryset = AuditLogManager.get_audit_logs(
                user=user,
                start_date=start_date,
                end_date=end_date,
                action_type=action_type,
                resource_type=resource_type,
                log_level=log_level,
                limit=limit
            )
        
        return queryset


class AuditLogDetailView(generics.RetrieveAPIView):
    """
    Retrieve specific audit log details
    """
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated, CanViewAuditLogs]
    
    def get_object(self):
        log_id = self.kwargs.get('log_id')
        
        # Get audit log
        try:
            if hasattr(AuditLogManager, 'objects'):
                # MongoDB
                audit_log = AuditLogManager.objects.get(log_id=log_id)
            else:
                # Django ORM fallback
                audit_log = AuditLog.objects.get(log_id=log_id)
        except:
            from .models import AuditLog
            audit_log = AuditLog.objects.get(log_id=log_id)
        
        # Check permissions
        if not self.has_permission(self.request, self, audit_log):
            self.permission_denied(self.request, 'Permission denied')
        
        return audit_log


class UserActivitySummaryView(APIView):
    """
    Get activity summary for a user
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, user_id=None):
        """
        Get activity summary for specified user or current user
        """
        # Determine which user to analyze
        if user_id:
            from apps.authentication.models import User
            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                return Response(
                    {'error': 'User not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            user = request.user
        
        # Check permissions
        if request.user.user_type not in ['ADMIN', 'VIGILANCE']:
            if request.user != user:
                return Response(
                    {'error': 'Permission denied'},
                    status=status.HTTP_403_FORBIDDEN
                )
        
        # Get days parameter
        days = int(request.query_params.get('days', 30))
        
        # Get activity summary
        summary = AuditLogManager.get_user_activity_summary(user, days)
        
        return Response(summary)


class SystemAuditStatsView(APIView):
    """
    Get system-wide audit statistics (admin only)
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        """
        Get comprehensive audit statistics
        """
        user = request.user
        
        # Only admin and vigilance can access
        if user.user_type not in ['ADMIN', 'VIGILANCE']:
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            # Get date range
            days = int(request.query_params.get('days', 30))
            end_date = timezone.now()
            start_date = end_date - timedelta(days=days)
            
            # Get all logs in date range
            logs = AuditLogManager.get_audit_logs(
                start_date=start_date,
                end_date=end_date,
                limit=10000  # Large limit for comprehensive stats
            )
            
            # Calculate statistics
            stats = {
                'period': f"Last {days} days",
                'total_logs': len(logs),
                'log_levels': {},
                'action_types': {},
                'resource_types': {},
                'user_types': {},
                'risk_distribution': {
                    'low': 0,
                    'medium': 0,
                    'high': 0,
                    'critical': 0
                },
                'security_events': 0,
                'high_risk_actions': 0,
                'daily_activity': {},
                'top_users': [],
                'top_resources': [],
                'error_rate': 0.0,
                'average_execution_time': 0.0
            }
            
            # Analyze logs
            for log in logs:
                # Count log levels
                log_level = log.log_level if hasattr(log, 'log_level') else 'INFO'
                stats['log_levels'][log_level] = stats['log_levels'].get(log_level, 0) + 1
                
                # Count action types
                action_type = log.action_type if hasattr(log, 'action_type') else 'UNKNOWN'
                stats['action_types'][action_type] = stats['action_types'].get(action_type, 0) + 1
                
                # Count resource types
                resource_type = log.resource_type if hasattr(log, 'resource_type') else 'UNKNOWN'
                stats['resource_types'][resource_type] = stats['resource_types'].get(resource_type, 0) + 1
                
                # Count user types
                user_type = log.user_type if hasattr(log, 'user_type') else 'UNKNOWN'
                stats['user_types'][user_type] = stats['user_types'].get(user_type, 0) + 1
                
                # Risk distribution
                risk_score = log.risk_score if hasattr(log, 'risk_score') else 0
                if risk_score < 40:
                    stats['risk_distribution']['low'] += 1
                elif risk_score < 70:
                    stats['risk_distribution']['medium'] += 1
                elif risk_score < 90:
                    stats['risk_distribution']['high'] += 1
                else:
                    stats['risk_distribution']['critical'] += 1
                
                # Security events
                if hasattr(log, 'security_flags') and log.security_flags:
                    stats['security_events'] += len(log.security_flags)
                
                # High risk actions (risk score >= 70)
                if risk_score >= 70:
                    stats['high_risk_actions'] += 1
                
                # Execution time
                execution_time = log.execution_time_ms if hasattr(log, 'execution_time_ms') else 0
                if execution_time > 0:
                    stats['total_execution_time'] = stats.get('total_execution_time', 0) + execution_time
                    stats['execution_count'] = stats.get('execution_count', 0) + 1
            
            # Calculate average execution time
            if stats.get('execution_count', 0) > 0:
                stats['average_execution_time'] = stats['total_execution_time'] / stats['execution_count']
            
            # Top users (by action count)
            user_action_counts = {}
            for log in logs:
                user_id = log.user_id if hasattr(log, 'user_id') else 'anonymous'
                user_action_counts[user_id] = user_action_counts.get(user_id, 0) + 1
            
            # Sort and get top 10
            top_user_ids = sorted(user_action_counts.items(), key=lambda x: x[1], reverse=True)[:10]
            stats['top_users'] = top_user_ids
            
            # Top resources (by action count)
            resource_action_counts = {}
            for log in logs:
                resource_key = f"{log.resource_type}:{log.resource_id}" if hasattr(log, 'resource_type') else 'unknown'
                resource_action_counts[resource_key] = resource_action_counts.get(resource_key, 0) + 1
            
            # Sort and get top 10
            top_resources = sorted(resource_action_counts.items(), key=lambda x: x[1], reverse=True)[:10]
            stats['top_resources'] = top_resources
            
            # Calculate error rate
            error_logs = [log for log in logs if hasattr(log, 'log_level') and log.log_level in ['ERROR', 'CRITICAL']]
            stats['error_rate'] = (len(error_logs) / len(logs) * 100) if logs else 0
            
            return Response(stats)
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ComplianceReportView(APIView):
    """
    Generate compliance report (admin only)
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        """
        Generate compliance report for specified period
        """
        user = request.user
        
        # Only admin can access compliance reports
        if user.user_type != 'ADMIN':
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            # Get date range
            days = int(request.query_params.get('days', 90))
            end_date = timezone.now()
            start_date = end_date - timedelta(days=days)
            
            # Get logs in date range
            logs = AuditLogManager.get_audit_logs(
                start_date=start_date,
                end_date=end_date,
                limit=50000
            )
            
            # Generate compliance report
            report = {
                'report_period': f"Last {days} days",
                'generated_at': timezone.now().isoformat(),
                'generated_by': user.get_full_name(),
                'total_audited_actions': len(logs),
                'compliance_summary': {
                    'legal_holds': 0,
                    'high_risk_actions': 0,
                    'security_incidents': 0,
                    'data_retention_compliance': True,
                    'audit_trail_integrity': True
                },
                'action_compliance': {
                    'LAND_REGISTRY': {
                        'total_actions': 0,
                        'compliant_actions': 0,
                        'non_compliant_actions': 0,
                        'compliance_rate': 0.0
                    },
                    'WORKFLOW': {
                        'total_actions': 0,
                        'compliant_actions': 0,
                        'non_compliant_actions': 0,
                        'compliance_rate': 0.0
                    },
                    'ALERTS': {
                        'total_actions': 0,
                        'delivered_alerts': 0,
                        'failed_deliveries': 0,
                        'delivery_rate': 0.0
                    },
                    'AI_ENGINE': {
                        'total_actions': 0,
                        'model_predictions': 0,
                        'accurate_predictions': 0,
                        'accuracy_rate': 0.0
                    }
                },
                'recommendations': [],
                'violations': []
            }
            
            # Analyze logs for compliance
            for log in logs:
                action_category = log.action_category if hasattr(log, 'action_category') else 'UNKNOWN'
                
                if action_category in report['compliance_summary']['action_compliance']:
                    report['compliance_summary']['action_compliance'][action_category]['total_actions'] += 1
                    
                    # Check for compliance flags
                    if hasattr(log, 'compliance_flags') and log.compliance_flags:
                        non_compliant = len(log.compliance_flags) > 0
                        if non_compliant:
                            report['compliance_summary']['action_compliance'][action_category]['non_compliant_actions'] += 1
                        else:
                            report['compliance_summary']['action_compliance'][action_category]['compliant_actions'] += 1
                    else:
                        report['compliance_summary']['action_compliance'][action_category]['compliant_actions'] += 1
                    
                    # Check for legal holds
                    if hasattr(log, 'legal_hold') and log.legal_hold:
                        report['compliance_summary']['legal_holds'] += 1
                
                    # Check for high risk
                    if hasattr(log, 'risk_score') and log.risk_score >= 70:
                        report['compliance_summary']['high_risk_actions'] += 1
                
                    # Check for security events
                    if hasattr(log, 'security_flags') and len(log.security_flags) > 0:
                        report['compliance_summary']['security_incidents'] += 1
            
            # Calculate compliance rates
            for category in report['compliance_summary']['action_compliance']:
                total = report['compliance_summary']['action_compliance'][category]['total_actions']
                if total > 0:
                    compliant = report['compliance_summary']['action_compliance'][category]['compliant_actions']
                    report['compliance_summary']['action_compliance'][category]['compliance_rate'] = (compliant / total) * 100
            
            # Generate recommendations
            if report['compliance_summary']['high_risk_actions'] > 0:
                report['recommendations'].append("Review high-risk actions and implement additional controls")
            
            if report['compliance_summary']['security_incidents'] > 0:
                report['recommendations'].append("Investigate security incidents and strengthen security measures")
            
            if report['compliance_summary']['legal_holds'] > 0:
                report['recommendations'].append("Address legal holds and ensure proper documentation")
            
            return Response(report)
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def export_audit_logs(request):
    """
    Export audit logs to CSV/JSON
    """
    user = request.user
    
    # Only admin and vigilance can export
    if user.user_type not in ['ADMIN', 'VIGILANCE']:
        return Response(
            {'error': 'Permission denied'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        # Get export parameters
        export_format = request.data.get('format', 'json')
        start_date = request.data.get('start_date')
        end_date = request.data.get('end_date')
        
        # Parse dates
        if start_date:
            start_date = datetime.fromisoformat(start_date)
        if end_date:
            end_date = datetime.fromisoformat(end_date)
        
        # Get logs
        logs = AuditLogManager.get_audit_logs(
            start_date=start_date,
            end_date=end_date,
            limit=10000  # Limit for export
        )
        
        # Convert to serializable format
        export_data = []
        for log in logs:
            log_dict = {}
            for field in ['log_id', 'timestamp', 'log_level', 'user_id', 'user_type', 
                          'user_name', 'user_mobile', 'action_type', 'action_category',
                          'resource_type', 'resource_id', 'risk_score']:
                if hasattr(log, field):
                    log_dict[field] = getattr(log, field)
            
            export_data.append(log_dict)
        
        if export_format == 'csv':
            # Return CSV response
            import csv
            from django.http import HttpResponse
            
            response = HttpResponse(content_type='text/csv')
            response['Content-Disposition'] = f'attachment; filename="audit_logs_{timezone.now().strftime("%Y%m%d_%H%M%S")}.csv"'
            
            writer = csv.writer(response)
            
            # Write header
            writer.writerow([
                'Log ID', 'Timestamp', 'Level', 'User ID', 'User Type',
                'User Name', 'Mobile', 'Action Type', 'Category',
                'Resource Type', 'Resource ID', 'Risk Score'
            ])
            
            # Write data
            for log in export_data:
                writer.writerow([
                    log.get('log_id', ''),
                    log.get('timestamp', ''),
                    log.get('log_level', ''),
                    log.get('user_id', ''),
                    log.get('user_type', ''),
                    log.get('user_name', ''),
                    log.get('user_mobile', ''),
                    log.get('action_type', ''),
                    log.get('action_category', ''),
                    log.get('resource_type', ''),
                    log.get('resource_id', ''),
                    log.get('risk_score', 0)
                ])
            
            return response
        else:
            # Return JSON response
            return Response({
                'export_format': export_format,
                'export_date': timezone.now().isoformat(),
                'total_records': len(export_data),
                'data': export_data
            })
            
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
