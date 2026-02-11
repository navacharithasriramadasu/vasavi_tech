"""
Utility functions for Audit operations
"""

import uuid
import json
import hashlib
from datetime import datetime, timedelta
from django.conf import settings
from django.utils import timezone


def generate_log_id():
    """
    Generate unique audit log ID
    """
    return str(uuid.uuid4())


def hash_ip_address(ip_address):
    """
    Hash IP address for privacy
    """
    if ip_address:
        return hashlib.sha256(ip_address.encode()).hexdigest()
    return None


def get_client_ip(request):
    """
    Get client IP address from request
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def get_user_agent_info(request):
    """
    Extract user agent information
    """
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    
    return {
        'raw': user_agent,
        'browser': _extract_browser_info(user_agent),
        'os': _extract_os_info(user_agent),
        'device_type': _detect_device_type(user_agent),
        'is_mobile': _is_mobile_device(user_agent),
        'is_bot': _is_bot(user_agent)
    }


def _extract_browser_info(user_agent):
    """
    Extract browser information from user agent
    """
    user_agent = user_agent.lower()
    
    browser_info = {
        'name': 'Unknown',
        'version': 'Unknown',
        'engine': 'Unknown'
    }
    
    # Common browser detection
    browsers = {
        'chrome': ['chrome', 'crios'],
        'firefox': ['firefox', 'fx'],
        'safari': ['safari', 'version'],
        'edge': ['edge', 'edg'],
        'opera': ['opera', 'opr'],
        'ie': ['msie', 'trident'],
    }
    
    for browser_name, identifiers in browsers.items():
        for identifier in identifiers:
            if identifier in user_agent:
                browser_info['name'] = browser_name.title()
                break
    
    # Extract version if available
    if browser_info['name'] != 'Unknown':
        version_start = user_agent.find(browser_info['name'].lower())
        if version_start != -1:
            version_end = user_agent.find(' ', version_start)
            if version_end != -1:
                browser_info['version'] = user_agent[version_start:version_end]
            else:
                browser_info['version'] = user_agent[version_start:]
    
    return browser_info


def _extract_os_info(user_agent):
    """
    Extract OS information from user agent
    """
    user_agent = user_agent.lower()
    
    os_info = {
        'name': 'Unknown',
        'version': 'Unknown',
        'platform': 'Unknown'
    }
    
    # Common OS detection
    os_patterns = {
        'windows': ['windows nt', 'win32'],
        'mac': ['macintosh', 'mac os x'],
        'linux': ['linux', 'ubuntu', 'debian', 'centos', 'redhat'],
        'android': ['android'],
        'ios': ['iphone', 'ipad', 'ipod'],
    }
    
    for os_name, identifiers in os_patterns.items():
        for identifier in identifiers:
            if identifier in user_agent:
                os_info['name'] = os_name.title()
                break
    
    return os_info


def _detect_device_type(user_agent):
    """
    Detect device type from user agent
    """
    user_agent = user_agent.lower()
    
    if _is_mobile_device(user_agent):
        if 'tablet' in user_agent or 'ipad' in user_agent:
            return 'TABLET'
        else:
            return 'MOBILE'
    elif 'smart-tv' in user_agent or 'tv' in user_agent:
        return 'SMART_TV'
    elif 'mobile' in user_agent:
        return 'FEATURE_PHONE'
    else:
        return 'DESKTOP'


def _is_mobile_device(user_agent):
    """
    Check if user agent indicates mobile device
    """
    mobile_indicators = [
        'mobile', 'android', 'iphone', 'ipad', 'ipod',
        'windows phone', 'blackberry',
        'opera mini', 'nokia',
        'samsung', 'motorola',
        'sonyericsson', 'lg',
        'htc', 'palm',
        'webos'
    ]
    
    return any(indicator in user_agent for indicator in mobile_indicators)


def _is_bot(user_agent):
    """
    Check if user agent indicates a bot
    """
    bot_indicators = [
        'bot', 'crawler', 'spider', 'scraper',
        'curl', 'wget', 'python-requests',
        'java', 'perl', 'ruby',
        'facebookexternalhit',
        'googlebot', 'bingbot',
        'slurp', 'yahoo! slurp',
        'duckduckbot',
        'ia_archiver'
    ]
    
    user_agent_lower = user_agent.lower()
    return any(indicator in user_agent_lower for indicator in bot_indicators)


def get_geolocation_from_ip(ip_address):
    """
    Get geolocation information from IP address
    """
    # Mock implementation - in production would use actual geolocation service
    return {
        'country': 'India',
        'region': 'Andhra Pradesh',
        'city': 'Visakhapatnam',
        'latitude': 17.6868,
        'longitude': 83.2185,
        'isp': 'Mock ISP',
        'organization': 'Mock Organization'
    }


def calculate_risk_score(action_type, user_type, resource_value=None, 
                        context=None, historical_data=None):
    """
    Calculate risk score for audit logging
    """
    base_score = 0.0
    
    # Action-based risk scoring
    action_risk_scores = {
        'LOGIN_SUCCESS': 5.0,
        'LOGIN_FAILED': 15.0,
        'LOGIN_LOCKOUT': 25.0,
        'PASSWORD_CHANGE': 10.0,
        'PROFILE_UPDATE': 5.0,
        'PERMISSION_CHANGE': 20.0,
        'DATA_EXPORT': 15.0,
        'SYSTEM_CONFIG': 30.0,
        'SECURITY_BREACH': 50.0,
        'FRAUD_DETECTED': 75.0,
        'CRITICAL_ERROR': 40.0,
        'DATA_CORRUPTION': 35.0,
        'UNAUTHORIZED_ACCESS': 45.0,
        'PRIVILEGE_ESCALATION': 60.0,
        'LEGAL_HOLD': 70.0,
        'COMPLIANCE_VIOLATION': 65.0,
    }
    
    base_score = action_risk_scores.get(action_type, 10.0)
    
    # User type risk adjustment
    user_risk_multipliers = {
        'LAND_OWNER': 1.0,
        'NOMINEE': 1.0,
        'VRO': 1.2,
        'TAHSILDAR': 1.5,
        'RDO': 2.0,
        'VIGILANCE': 0.8,  # Lower risk for vigilance
        'ADMIN': 0.5,  # Lower risk for admin with proper access
    }
    
    user_multiplier = user_risk_multipliers.get(user_type, 1.0)
    base_score *= user_multiplier
    
    # Resource value risk adjustment
    if resource_value and isinstance(resource_value, (int, float)):
        if resource_value > 1000000:  # High value transaction
            base_score += 20.0
        elif resource_value > 100000:
            base_score += 10.0
        elif resource_value > 10000:
            base_score += 5.0
    
    # Context-based risk adjustment
    if context:
        # Unusual location
        if context.get('unusual_location'):
            base_score += 15.0
        
        # Unusual time
        if context.get('unusual_time'):
            base_score += 10.0
        
        # High-frequency actions
        if context.get('high_frequency'):
            base_score += 25.0
        
        # New user
        if context.get('new_user'):
            base_score += 20.0
        
        # Suspicious patterns
        if context.get('suspicious_patterns'):
            base_score += 30.0
    
    # Historical data risk adjustment
    if historical_data:
        # Previous violations
        if historical_data.get('previous_violations', 0) > 0:
            base_score += 10.0 * historical_data['previous_violations']
        
        # Risk history
        if historical_data.get('risk_history'):
            avg_risk = historical_data['risk_history'].get('average_risk_score', 0)
            if avg_risk > 50:
                base_score += 15.0
    
    # Cap at 100
    return min(base_score, 100.0)


def determine_security_flags(action_type, user_type, context=None, error_details=None):
    """
    Determine security flags for audit logging
    """
    flags = []
    
    # Action-based flags
    if action_type in ['LOGIN_FAILED', 'UNAUTHORIZED_ACCESS', 'SECURITY_BREACH']:
        flags.append('AUTHENTICATION_FAILURE')
    
    if action_type == 'PRIVILEGE_ESCALATION':
        flags.append('PRIVILEGE_BREACH')
    
    if action_type == 'COMPLIANCE_VIOLATION':
        flags.append('COMPLIANCE_VIOLATION')
    
    if action_type == 'FRAUD_DETECTED':
        flags.append('FRAUD_ATTEMPT')
    
    if action_type == 'DATA_CORRUPTION':
        flags.append('DATA_INTEGRITY_ISSUE')
    
    if action_type == 'LEGAL_HOLD':
        flags.append('LEGAL_HOLD_ACTIVE')
    
    # Context-based flags
    if context:
        if context.get('multiple_failed_attempts'):
            flags.append('BRUTE_FORCE_ATTACK')
        
        if context.get('unusual_access_pattern'):
            flags.append('UNUSUAL_ACCESS_PATTERN')
        
        if context.get('privilege_escalation'):
            flags.append('PRIVILEGE_ESCALATION')
        
        if context.get('data_exfiltration'):
            flags.append('DATA_EXFILTRATION')
        
        if context.get('unauthorized_system_access'):
            flags.append('UNAUTHORIZED_SYSTEM_ACCESS')
    
    # Error-based flags
    if error_details:
        if 'database' in str(error_details).lower():
            flags.append('DATABASE_ERROR')
        
        if 'permission' in str(error_details).lower():
            flags.append('PERMISSION_ERROR')
        
        if 'authentication' in str(error_details).lower():
            flags.append('AUTHENTICATION_ERROR')
    
    if 'security' in str(error_details).lower():
            flags.append('SECURITY_ERROR')
    
    return flags


def format_audit_message(action_type, resource_info=None, user_info=None, details=None):
    """
    Format human-readable audit message
    """
    messages = {
        'LOGIN_SUCCESS': f"User {user_info.get('name', 'Unknown')} logged in successfully",
        'LOGIN_FAILED': f"Failed login attempt for user {user_info.get('name', 'Unknown')}",
        'LOGIN_LOCKOUT': f"Account locked for user {user_info.get('name', 'Unknown')} due to multiple failed attempts",
        'PASSWORD_CHANGE': f"Password changed for user {user_info.get('name', 'Unknown')}",
        'PROFILE_UPDATE': f"Profile updated for user {user_info.get('name', 'Unknown')}",
        'PERMISSION_CHANGE': f"Permission changed for user {user_info.get('name', 'Unknown')}",
        'DATA_EXPORT': f"Data exported by user {user_info.get('name', 'Unknown')}",
        'SYSTEM_CONFIG': f"System configuration changed by {user_info.get('name', 'Unknown')}",
        'SECURITY_BREACH': f"Security breach detected: {details.get('description', 'Unknown')}",
        'FRAUD_DETECTED': f"Fraudulent activity detected: {details.get('description', 'Unknown')}",
        'CRITICAL_ERROR': f"Critical system error: {details.get('description', 'Unknown')}",
        'DATA_CORRUPTION': f"Data corruption detected: {details.get('description', 'unknown')}",
        'UNAUTHORIZED_ACCESS': f"Unauthorized access attempt: {details.get('description', 'Unknown')}",
        'PRIVILEGE_ESCALATION': f"Privilege escalation detected: {details.get('description', 'Unknown')}",
        'LEGAL_HOLD': f"Legal hold placed: {details.get('description', 'Unknown')}",
        'COMPLIANCE_VIOLATION': f"Compliance violation: {details.get('description', 'Unknown')}",
        'MUTATION_INITIATED': f"Mutation initiated for {resource_info.get('ulpid', 'Unknown')}",
        'MUTATION_APPROVED': f"Mutation approved for {resource_info.get('ulpid', 'Unknown')}",
        'MUTATION_REJECTED': f"Mutation rejected for {resource_info.get('ulpid', 'Unknown')}",
        'BLOCKING_INITIATED': f"Record blocking initiated for {resource_info.get('ulpid', 'Unknown')}",
        'BLOCKING_APPROVED': f"Record blocking approved for {resource_info.get('ulpid', 'Unknown')}",
        'DOCUMENT_UPLOADED': f"Document uploaded for {resource_info.get('ulpid', 'Unknown')}",
        'AI_ANALYSIS_COMPLETED': f"AI analysis completed for {resource_info.get('type', 'Unknown')}",
        'ALERT_SENT': f"Alert sent to {resource_info.get('recipient', 'Unknown')}",
        'SYSTEM_BACKUP': f"System backup completed: {details.get('description', 'Unknown')}",
    }
    
    message = messages.get(action_type, f"Action: {action_type}")
    
    if resource_info:
        if 'ulpid' in resource_info:
            message += f" for land parcel {resource_info['ulpid']}"
        elif 'document_id' in resource_info:
            message += f" for document {resource_info['document_id']}"
    
    if user_info:
        message += f" by user {user_info.get('name', 'Unknown')} ({user_info.get('user_type', 'Unknown')})"
    
    if details and details.get('description'):
        message += f" - {details['description']}"
    
    return message


def extract_compliance_flags(log_entry):
    """
    Extract compliance flags from audit log entry
    """
    flags = []
    
    if hasattr(log_entry, 'compliance_flags'):
        flags = log_entry.compliance_flags
    
    # Add common compliance checks
    if log_entry.risk_score >= 80:
        flags.append('HIGH_RISK_ACTIVITY')
    
    if log_entry.security_flags:
        flags.extend(log_entry.security_flags)
    
    if log_entry.legal_hold:
        flags.append('LEGAL_HOLD_ACTIVE')
    
    if log_entry.action_type in ['PRIVILEGE_ESCALATION', 'COMPLIANCE_VIOLATION']:
        flags.append('COMPLIANCE_ISSUE')
    
    return flags


def create_correlation_id(parent_log_id=None, correlation_type=None):
    """
    Create correlation ID for related audit entries
    """
    if correlation_type:
        correlation_id = f"{correlation_type}_{generate_log_id()[:8]}"
    else:
        correlation_id = generate_log_id()
    
    if parent_log_id:
        correlation_id = f"{parent_log_id}_{correlation_id}"
    
    return correlation_id


def sanitize_for_logging(data):
    """
    Sanitize data for audit logging
    """
    if isinstance(data, dict):
        sanitized = {}
        for key, value in data.items():
            if key in ['password', 'token', 'secret', 'key', 'credential']:
                sanitized[key] = '[REDACTED]'
            elif isinstance(value, str):
                sanitized[key] = value[:500]  # Limit string length
            else:
                sanitized[key] = value
        return sanitized
    elif isinstance(data, (list, tuple)):
        return [sanitize_for_logging(item) for item in data]
    else:
        return data


def calculate_execution_time(start_time, end_time):
    """
    Calculate execution time in milliseconds
    """
    if start_time and end_time:
        return int((end_time - start_time).total_seconds() * 1000)
    return 0


def format_timestamp_for_audit(timestamp):
    """
    Format timestamp for audit logging
    """
    if timestamp:
        return timestamp.isoformat()
    return timezone.now().isoformat()


def get_database_queries_info():
    """
    Get database query information for audit logging
    """
    from django.db import connection
    
    queries = connection.queries
    query_info = []
    
    if queries:
        for query in queries:
            query_info.append({
                'sql': query['sql'],
                'time': query['time'],
                'affected_rows': query.get('affected_rows'),
                'operation': query.get('operation', 'unknown'),
            })
    
    return query_info


def check_data_retention_compliance(log_entry):
    """
    Check if log entry complies with data retention policies
    """
    if not hasattr(log_entry, 'created_at'):
        return False
    
    # Check if log is older than retention period
    retention_days = getattr(log_entry, 'data_retention_days', 2555)
    cutoff_date = timezone.now() - timedelta(days=retention_days)
    
    return log_entry.created_at < cutoff_date


def generate_audit_trail(log_entry, related_entries=None):
    """
    Generate audit trail for related entries
    """
    trail = [log_entry]
    
    if related_entries:
        trail.extend(related_entries)
    
    # Sort by timestamp
    trail.sort(key=lambda x: x.timestamp if hasattr(x, 'timestamp') else timezone.now(), reverse=True)
    
    return trail


def mask_sensitive_data(data):
    """
    Mask sensitive data for audit logging
    """
    if isinstance(data, str):
        # Mask common sensitive patterns
        sensitive_patterns = [
            r'\b\d{3,4}\b',  # Aadhaar numbers
            r'\d{4}[-\d{3}\b',  # Credit card numbers
            r'(?i=)[\d-]+',  # Potential PAN numbers
            r'(?:\d{4}[-\s]\d{4})',  # Credit card numbers
            r'password[:i=]',
            r'secret[:i=]',
            r'token[:i=]',
            r'key[:i=]',
        ]
        
        masked_data = data
        for pattern in sensitive_patterns:
            masked_data = re.sub(pattern, '[REDACTED]', masked_data, flags=re.IGNORECASE)
        
        return masked_data
    elif isinstance(data, dict):
        masked_data = {}
        for key, value in data.items():
            if isinstance(value, (str, bytes)):
                masked_data[key] = mask_sensitive_data(value)
            else:
                masked_data[key] = value
        return masked_data
    else:
        return data


def validate_audit_data(data):
    """
    Validate audit data for logging
    """
    errors = []
    
    # Check required fields
    required_fields = ['action_type', 'action_category']
    for field in required_fields:
        if field not in data:
            errors.append(f"Missing required field: {field}")
    
    # Validate data types
    type_validations = {
        'risk_score': (int, float),
        'execution_time_ms': int,
        'data_retention_days': int,
    }
    
    for field, expected_type in type_validations.items():
        if field in data:
            if not isinstance(data[field], expected_type):
                errors.append(f"Field {field} must be of type {expected_type}")
    
    return len(errors) == 0, errors
