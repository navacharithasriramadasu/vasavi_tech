"""
Comprehensive models for all VRO functions
"""

from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class DigitizationRequest(models.Model):
    """Model for land record digitization requests"""
    
    STATUS_CHOICES = [
        ('PENDING_VERIFICATION', 'Pending Verification'),
        ('VERIFIED', 'Verified'),
        ('REJECTED', 'Rejected'),
        ('ACTIVE', 'Active'),
    ]
    
    land_parcel = models.ForeignKey('land_registry.LandParcel', on_delete=models.CASCADE)
    initiated_by = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='PENDING_VERIFICATION')
    document = models.FileField(upload_to='digitization_docs/', null=True, blank=True)
    created_date = models.DateTimeField(auto_now_add=True)
    verified_date = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='digitization_verifier')
    remarks = models.TextField(blank=True)
    
    def __str__(self):
        return f"DigitizationRequest {self.id} - {self.land_parcel.ulpid}"

class MutationRequest(models.Model):
    """Model for mutation requests with consent tracking"""
    
    STATUS_CHOICES = [
        ('PENDING_CONSENT', 'Pending Consent'),
        ('OWNER_APPROVED', 'Owner Approved'),
        ('NOMINEE_APPROVED', 'Nominee Approved'),
        ('BOTH_APPROVED', 'Both Approved'),
        ('OWNER_REJECTED', 'Owner Rejected'),
        ('NOMINEE_REJECTED', 'Nominee Rejected'),
        ('AI_REVIEW', 'AI Review'),
        ('TAHSILDAR_REVIEW', 'Tahsildar Review'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]
    
    CONSENT_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]
    
    REASON_CHOICES = [
        ('SALE', 'Sale'),
        ('INHERITANCE', 'Inheritance'),
        ('CORRECTION', 'Correction'),
        ('GIFT', 'Gift'),
        ('PARTITION', 'Partition'),
    ]
    
    land_parcel = models.ForeignKey('land_registry.LandParcel', on_delete=models.CASCADE)
    initiated_by = models.ForeignKey(User, on_delete=models.CASCADE)
    mutation_reason = models.CharField(max_length=50, choices=REASON_CHOICES)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='PENDING_CONSENT')
    
    # Consent tracking
    owner_consent = models.CharField(max_length=20, choices=CONSENT_CHOICES, default='PENDING')
    nominee_consent = models.CharField(max_length=20, choices=CONSENT_CHOICES, default='PENDING')
    owner_consent_date = models.DateTimeField(null=True, blank=True)
    nominee_consent_date = models.DateTimeField(null=True, blank=True)
    
    # Documents
    supporting_document = models.FileField(upload_to='mutation_docs/', null=True, blank=True)
    
    # AI Analysis
    ai_risk_score = models.DecimalField(max_digits=3, decimal_places=1, null=True, blank=True)
    ai_risk_reason = models.TextField(blank=True)
    
    # Approvals
    tahsildar_approval = models.BooleanField(default=False)
    tahsildar_approval_date = models.DateTimeField(null=True, blank=True)
    tahsildar_remarks = models.TextField(blank=True)
    
    created_date = models.DateTimeField(auto_now_add=True)
    completed_date = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"MutationRequest {self.id} - {self.land_parcel.ulpid}"

class SaleRequest(models.Model):
    """Model for sale requests"""
    
    STATUS_CHOICES = [
        ('PENDING_CONSENT', 'Pending Consent'),
        ('CONSENT_APPROVED', 'Consent Approved'),
        ('DOCUMENT_VERIFICATION', 'Document Verification'),
        ('TAHSILDAR_APPROVAL', 'Tahsildar Approval'),
        ('REGISTERED', 'Registered'),
        ('REJECTED', 'Rejected'),
    ]
    
    land_parcel = models.ForeignKey('land_registry.LandParcel', on_delete=models.CASCADE)
    initiated_by = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='PENDING_CONSENT')
    
    # Sale details
    buyer_name = models.CharField(max_length=200)
    buyer_mobile = models.CharField(max_length=10)
    sale_amount = models.DecimalField(max_digits=12, decimal_places=2)
    
    # Documents
    sale_document = models.FileField(upload_to='sale_docs/', null=True, blank=True)
    
    # Consent
    owner_consent = models.CharField(max_length=20, default='PENDING')
    nominee_consent = models.CharField(max_length=20, default='PENDING')
    
    created_date = models.DateTimeField(auto_now_add=True)
    completed_date = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"SaleRequest {self.id} - {self.land_parcel.ulpid}"

class InheritanceRequest(models.Model):
    """Model for inheritance requests"""
    
    STATUS_CHOICES = [
        ('PENDING_CONSENT', 'Pending Consent'),
        ('CONSENT_APPROVED', 'Consent Approved'),
        ('DOCUMENT_VERIFICATION', 'Document Verification'),
        ('LEGAL_VERIFICATION', 'Legal Verification'),
        ('TAHSILDAR_APPROVAL', 'Tahsildar Approval'),
        ('TRANSFERRED', 'Transferred'),
        ('REJECTED', 'Rejected'),
    ]
    
    land_parcel = models.ForeignKey('land_registry.LandParcel', on_delete=models.CASCADE)
    initiated_by = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='PENDING_CONSENT')
    
    # Inheritance details
    heir_name = models.CharField(max_length=200)
    heir_mobile = models.CharField(max_length=10)
    relationship = models.CharField(max_length=100)
    
    # Documents
    inheritance_document = models.FileField(upload_to='inheritance_docs/', null=True, blank=True)
    death_certificate = models.FileField(upload_to='death_certificates/', null=True, blank=True)
    
    # Consent
    owner_consent = models.CharField(max_length=20, default='PENDING')
    nominee_consent = models.CharField(max_length=20, default='PENDING')
    
    created_date = models.DateTimeField(auto_now_add=True)
    completed_date = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"InheritanceRequest {self.id} - {self.land_parcel.ulpid}"

class LandDocument(models.Model):
    """Model for land documents with OCR and verification"""
    
    DOCUMENT_TYPES = [
        ('TITLE_DEED', 'Title Deed'),
        ('SALE_DEED', 'Sale Deed'),
        ('INHERITANCE_DEED', 'Inheritance Deed'),
        ('COURT_ORDER', 'Court Order'),
        ('GOVT_ORDER', 'Government Order'),
        ('IDENTITY_PROOF', 'Identity Proof'),
        ('ADDRESS_PROOF', 'Address Proof'),
        ('OTHER', 'Other'),
    ]
    
    land_parcel = models.ForeignKey('land_registry.LandParcel', on_delete=models.CASCADE)
    document_type = models.CharField(max_length=50, choices=DOCUMENT_TYPES)
    file = models.FileField(upload_to='land_documents/')
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # OCR and ML verification
    ocr_text = models.TextField(blank=True)
    fake_probability = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True)
    verification_status = models.CharField(max_length=20, default='PENDING')
    
    # Manual verification
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='document_verifier')
    verification_date = models.DateTimeField(null=True, blank=True)
    verification_remarks = models.TextField(blank=True)
    
    uploaded_date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"LandDocument {self.id} - {self.land_parcel.ulpid} - {self.document_type}"

class AIRiskAnalysis(models.Model):
    """Model for AI risk analysis results"""
    
    land_parcel = models.ForeignKey('land_registry.LandParcel', on_delete=models.CASCADE)
    analyzed_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # Risk metrics
    risk_score = models.DecimalField(max_digits=3, decimal_places=1)
    risk_level = models.CharField(max_length=20)  # LOW, MEDIUM, HIGH, CRITICAL
    risk_factors = models.JSONField(default=list)
    
    # Analysis details
    analysis_type = models.CharField(max_length=50)  # MUTATION, SALE, GENERAL
    analysis_reason = models.TextField()
    recommendations = models.TextField(blank=True)
    
    analyzed_date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"AI Risk Analysis {self.id} - {self.land_parcel.ulpid}"

class ConsentLog(models.Model):
    """Model for tracking all consent activities"""
    
    CONSENT_TYPES = [
        ('MUTATION', 'Mutation'),
        ('SALE', 'Sale'),
        ('INHERITANCE', 'Inheritance'),
        ('BLOCKING', 'Blocking'),
    ]
    
    CONSENT_ACTIONS = [
        ('REQUESTED', 'Requested'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('EXPIRED', 'Expired'),
    ]
    
    land_parcel = models.ForeignKey('land_registry.LandParcel', on_delete=models.CASCADE)
    consent_type = models.CharField(max_length=50, choices=CONSENT_TYPES)
    user_type = models.CharField(max_length=20)  # OWNER, NOMINEE
    user_mobile = models.CharField(max_length=10)
    action = models.CharField(max_length=20, choices=CONSENT_ACTIONS)
    
    # Related request
    mutation_request = models.ForeignKey(MutationRequest, on_delete=models.SET_NULL, null=True, blank=True)
    sale_request = models.ForeignKey(SaleRequest, on_delete=models.SET_NULL, null=True, blank=True)
    inheritance_request = models.ForeignKey(InheritanceRequest, on_delete=models.SET_NULL, null=True, blank=True)
    
    action_date = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    
    def __str__(self):
        return f"ConsentLog {self.id} - {self.land_parcel.ulpid} - {self.action}"

class AuditLog(models.Model):
    """Model for comprehensive audit logging"""
    
    ACTION_TYPES = [
        ('VIEW', 'View'),
        ('CREATE', 'Create'),
        ('UPDATE', 'Update'),
        ('DELETE', 'Delete'),
        ('UPLOAD', 'Upload'),
        ('DOWNLOAD', 'Download'),
        ('APPROVE', 'Approve'),
        ('REJECT', 'Reject'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    action_type = models.CharField(max_length=20, choices=ACTION_TYPES)
    action_details = models.TextField()
    
    # Target object
    land_parcel = models.ForeignKey('land_registry.LandParcel', on_delete=models.SET_NULL, null=True, blank=True)
    object_type = models.CharField(max_length=50)  # LandParcel, MutationRequest, etc.
    object_id = models.PositiveIntegerField(null=True, blank=True)
    
    # Additional details
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    session_id = models.CharField(max_length=100, blank=True)
    
    # Consent status at time of action
    owner_consent_status = models.CharField(max_length=20, blank=True)
    nominee_consent_status = models.CharField(max_length=20, blank=True)
    
    # Alert delivery status
    alert_sent_to_owner = models.BooleanField(default=False)
    alert_sent_to_nominee = models.BooleanField(default=False)
    alert_delivery_status = models.TextField(blank=True)
    
    action_date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"AuditLog {self.id} - {self.user.get_full_name()} - {self.action_type}"
