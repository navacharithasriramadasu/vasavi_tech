"""
User and Role Models for Intelligent Land Registry System
Implements Role-Based Access Control (RBAC) for government officials and land owners
"""

import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _
from cryptography.fernet import Fernet
from django.conf import settings
import phonenumbers
from datetime import datetime, timedelta
import hashlib


class User(AbstractUser):
    """
    Custom User model extending Django's AbstractUser
    Supports both land owners and government officials
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_type = models.CharField(
        max_length=20,
        choices=[
            ('LAND_OWNER', 'Land Owner'),
            ('NOMINEE', 'Nominee'),
            ('VRO', 'Village Revenue Officer'),
            ('TAHSILDAR', 'Tahsildar'),
            ('RDO', 'Revenue Divisional Officer'),
            ('VIGILANCE', 'Vigilance Officer'),
            ('ADMIN', 'System Administrator'),
        ],
        default='LAND_OWNER'
    )
    
    # Personal Information (encrypted for privacy)
    aadhaar_number = models.CharField(
        max_length=12,
        validators=[RegexValidator(r'^\d{12}$', 'Aadhaar must be exactly 12 digits')],
        unique=True,
        null=True,
        blank=True
    )
    encrypted_aadhaar = models.TextField(null=True, blank=True)
    
    # Contact Information
    mobile_number = models.CharField(
        max_length=15,
        validators=[RegexValidator(r'^\+?1?\d{9,15}$', 'Enter a valid mobile number')],
        unique=True
    )
    mobile_verified = models.BooleanField(default=False)
    mobile_verification_otp = models.CharField(max_length=6, null=True, blank=True)
    mobile_verification_expires = models.DateTimeField(null=True, blank=True)
    
    # Alternative contact for feature phone users
    alternative_mobile = models.CharField(
        max_length=15,
        validators=[RegexValidator(r'^\+?1?\d{9,15}$', 'Enter a valid mobile number')],
        null=True,
        blank=True
    )
    
    # Government officials specific fields
    employee_id = models.CharField(max_length=20, unique=True, null=True, blank=True)
    jurisdiction_code = models.CharField(max_length=20, null=True, blank=True)
    office_address = models.TextField(null=True, blank=True)
    designation = models.CharField(max_length=100, null=True, blank=True)
    
    # Status and timestamps
    is_active = models.BooleanField(default=True)
    is_kyc_verified = models.BooleanField(default=False)
    is_feature_phone_user = models.BooleanField(default=False)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Security fields
    failed_login_attempts = models.PositiveIntegerField(default=0)
    account_locked_until = models.DateTimeField(null=True, blank=True)
    password_changed_at = models.DateTimeField(auto_now=True)
    
    USERNAME_FIELD = 'mobile_number'
    REQUIRED_FIELDS = ['email', 'first_name', 'last_name']
    
    class Meta:
        app_label = 'authentication'
        db_table = 'auth_users'
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        indexes = [
            models.Index(fields=['mobile_number']),
            models.Index(fields=['user_type']),
            models.Index(fields=['aadhaar_number']),
            models.Index(fields=['employee_id']),
            models.Index(fields=['jurisdiction_code']),
        ]
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.mobile_number})"
    
    def save(self, *args, **kwargs):
        """Encrypt sensitive data before saving"""
        if self.aadhaar_number:
            self.encrypted_aadhaar = self._encrypt_field(self.aadhaar_number)
            self.aadhaar_number = None  # Don't store plain aadhaar
        
        super().save(*args, **kwargs)
    
    def _encrypt_field(self, value):
        """Encrypt sensitive field using Fernet"""
        f = Fernet(settings.FIELD_ENCRYPTION_KEY)
        return f.encrypt(value.encode()).decode()
    
    def _decrypt_field(self, encrypted_value):
        """Decrypt sensitive field"""
        if not encrypted_value:
            return None
        f = Fernet(settings.FIELD_ENCRYPTION_KEY)
        return f.decrypt(encrypted_value.encode()).decode()
    
    def get_decrypted_aadhaar(self):
        """Get decrypted Aadhaar number"""
        return self._decrypt_field(self.encrypted_aadhaar)
    
    def is_account_locked(self):
        """Check if account is locked due to failed attempts"""
        if self.account_locked_until:
            return datetime.now() < self.account_locked_until.replace(tzinfo=None)
        return False
    
    def can_perform_action(self, action):
        """Check if user can perform specific action based on role"""
        permissions = {
            'LAND_OWNER': ['view_own_land', 'consent_mutation', 'nominee_management'],
            'NOMINEE': ['view_nominated_land', 'consent_mutation'],
            'VRO': ['initiate_mutation', 'verify_documents', 'view_jurisdiction_land'],
            'TAHSILDAR': ['approve_mutation', 'block_records', 'view_jurisdiction_land'],
            'RDO': ['approve_mutation', 'block_records', 'escalate_cases', 'view_division_land'],
            'VIGILANCE': ['view_all_audit_logs', 'investigate_fraud', 'access_sensitive_data'],
            'ADMIN': ['system_management', 'user_management', 'view_all_data'],
        }
        return action in permissions.get(self.user_type, [])
    
    def get_jurisdiction_filter(self):
        """Get jurisdiction filter for data access"""
        if self.user_type in ['ADMIN', 'VIGILANCE']:
            return {}  # Full access
        
        if self.user_type == 'RDO':
            return {'revenue_division_code': self.jurisdiction_code}
        
        if self.user_type == 'TAHSILDAR':
            return {'taluk_code': self.jurisdiction_code}
        
        if self.user_type == 'VRO':
            return {'village_code': self.jurisdiction_code}
        
        return {}  # Land owners and nominees have different access patterns


class UserProfile(models.Model):
    """
    Extended user profile for additional information
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    
    # Demographic information
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(
        max_length=10,
        choices=[('MALE', 'Male'), ('FEMALE', 'Female'), ('OTHER', 'Other')],
        null=True,
        blank=True
    )
    
    # Address information
    permanent_address = models.TextField()
    temporary_address = models.TextField(null=True, blank=True)
    pincode = models.CharField(max_length=6, validators=[RegexValidator(r'^\d{6}$')])
    
    # Communication preferences
    preferred_language = models.CharField(
        max_length=10,
        choices=[
            ('EN', 'English'),
            ('HI', 'Hindi'),
            ('TE', 'Telugu'),
            ('TA', 'Tamil'),
            ('KN', 'Kannada'),
            ('ML', 'Malayalam'),
        ],
        default='EN'
    )
    sms_enabled = models.BooleanField(default=True)
    ivr_enabled = models.BooleanField(default=True)
    ussd_enabled = models.BooleanField(default=True)
    
    # Digital literacy
    has_smartphone = models.BooleanField(default=False)
    internet_access = models.BooleanField(default=False)
    digital_literacy_level = models.CharField(
        max_length=20,
        choices=[
            ('NONE', 'None'),
            ('BASIC', 'Basic'),
            ('INTERMEDIATE', 'Intermediate'),
            ('ADVANCED', 'Advanced'),
        ],
        default='NONE'
    )
    
    # Government identification
    pan_number = models.CharField(max_length=10, null=True, blank=True)
    voter_id = models.CharField(max_length=20, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_profiles'
        indexes = [
            models.Index(fields=['pincode']),
            models.Index(fields=['user']),
        ]
    
    def __str__(self):
        return f"Profile of {self.user.get_full_name()}"


class NomineeRelationship(models.Model):
    """
    Nominee relationships for land owners
    Ensures dual authorization for land transactions
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    land_owner = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='nominee_relationships'
    )
    nominee = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='nominations'
    )
    
    # Relationship details
    relationship_type = models.CharField(
        max_length=20,
        choices=[
            ('SPOUSE', 'Spouse'),
            ('CHILD', 'Child'),
            ('PARENT', 'Parent'),
            ('SIBLING', 'Sibling'),
            ('RELATIVE', 'Relative'),
            ('TRUSTEE', 'Legal Trustee'),
            ('OTHER', 'Other'),
        ]
    )
    relationship_description = models.CharField(max_length=100, null=True, blank=True)
    
    # Legal documentation
    nominee_proof_document = models.FileField(
        upload_to='nominee_documents/',
        null=True,
        blank=True
    )
    legal_document_number = models.CharField(max_length=50, null=True, blank=True)
    
    # Permissions and restrictions
    can_consent_mutations = models.BooleanField(default=True)
    can_view_records = models.BooleanField(default=True)
    can_initiate_actions = models.BooleanField(default=False)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    verification_date = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_nominees'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'nominee_relationships'
        unique_together = ['land_owner', 'nominee']
        indexes = [
            models.Index(fields=['land_owner', 'is_active']),
            models.Index(fields=['nominee', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.nominee.get_full_name()} -> {self.land_owner.get_full_name()} ({self.relationship_type})"
    
    def is_valid(self):
        """Check if nominee relationship is valid and not expired"""
        if not self.is_active or not self.is_verified:
            return False
        if self.expires_at and datetime.now() > self.expires_at.replace(tzinfo=None):
            return False
        return True


class RolePermission(models.Model):
    """
    Role-based permissions for fine-grained access control
    """
    ROLE_CHOICES = [
        ('LAND_OWNER', 'Land Owner'),
        ('NOMINEE', 'Nominee'),
        ('VRO', 'Village Revenue Officer'),
        ('TAHSILDAR', 'Tahsildar'),
        ('RDO', 'Revenue Divisional Officer'),
        ('VIGILANCE', 'Vigilance Officer'),
        ('ADMIN', 'System Administrator'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    permission = models.CharField(max_length=100)
    description = models.TextField()
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'role_permissions'
        unique_together = ['role', 'permission']
        indexes = [
            models.Index(fields=['role', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.role}: {self.permission}"


class UserSession(models.Model):
    """
    Track user sessions for security and audit
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sessions')
    session_key = models.CharField(max_length=40, unique=True)
    
    # Session details
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    device_type = models.CharField(
        max_length=20,
        choices=[
            ('DESKTOP', 'Desktop'),
            ('MOBILE', 'Mobile'),
            ('TABLET', 'Tablet'),
            ('FEATURE_PHONE', 'Feature Phone'),
            ('UNKNOWN', 'Unknown'),
        ],
        default='UNKNOWN'
    )
    
    # Location information
    country = models.CharField(max_length=100, null=True, blank=True)
    state = models.CharField(max_length=100, null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    
    # Session status
    is_active = models.BooleanField(default=True)
    last_activity = models.DateTimeField(auto_now=True)
    logout_time = models.DateTimeField(null=True, blank=True)
    
    # Security flags
    is_suspicious = models.BooleanField(default=False)
    risk_score = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'user_sessions'
        indexes = [
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['session_key']),
            models.Index(fields=['ip_address']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"Session {self.session_key[:8]}... for {self.user.get_full_name()}"


class FailedLoginAttempt(models.Model):
    """
    Track failed login attempts for security monitoring
    """
    username = models.CharField(max_length=150)  # Can be mobile number or username
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    
    # Attempt details
    failure_reason = models.CharField(
        max_length=50,
        choices=[
            ('INVALID_CREDENTIALS', 'Invalid Credentials'),
            ('ACCOUNT_LOCKED', 'Account Locked'),
            ('USER_NOT_FOUND', 'User Not Found'),
            ('INACTIVE_ACCOUNT', 'Inactive Account'),
            ('RATE_LIMITED', 'Rate Limited'),
            ('OTHER', 'Other'),
        ]
    )
    
    # Geographic information
    country = models.CharField(max_length=100, null=True, blank=True)
    state = models.CharField(max_length=100, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'failed_login_attempts'
        indexes = [
            models.Index(fields=['username', 'created_at']),
            models.Index(fields=['ip_address', 'created_at']),
        ]
    
    def __str__(self):
        return f"Failed login for {self.username} from {self.ip_address}"
