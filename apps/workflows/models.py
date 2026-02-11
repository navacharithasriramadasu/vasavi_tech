"""
Workflow Models for Intelligent Land Registry System
Handles digitization, mutation, blocking, sale/inheritance with dual consent
"""

import uuid
from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from cryptography.fernet import Fernet

from apps.authentication.models import User
from apps.land_registry.models import LandParcel


class DigitizationRequest(models.Model):
    """Land record digitization request - VRO initiates, Tahsildar verifies"""
    
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('IN_PROGRESS', 'In Progress'),
        ('VERIFICATION_REQUIRED', 'Verification Required'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ulpid = models.CharField(max_length=50, unique=True)
    survey_number = models.CharField(max_length=50)
    village = models.CharField(max_length=100)
    mandal = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    owner_name = models.CharField(max_length=200)
    owner_mobile = models.CharField(max_length=20)
    nominee_mobile = models.CharField(max_length=20)
    
    # Document uploads
    title_deed = models.FileField(upload_to='documents/title_deeds/', null=True, blank=True)
    survey_map = models.FileField(upload_to='documents/survey_maps/', null=True, blank=True)
    ownership_proof = models.FileField(upload_to='documents/ownership_proofs/', null=True, blank=True)
    
    # Status tracking
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default='PENDING')
    initiated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='digitization_requests')
    initiated_at = models.DateTimeField(auto_now_add=True)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_digitizations')
    verified_at = models.DateTimeField(null=True, blank=True)
    
    # Remarks
    verification_remarks = models.TextField(blank=True)
    rejection_reason = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-initiated_at']
    
    def __str__(self):
        return f"Digitization {self.ulpid} - {self.status}"


class MutationRequest(models.Model):
    """Land mutation request with mandatory dual consent"""
    
    STATUS_CHOICES = [
        ('PENDING_CONSENT', 'Pending Consent'),
        ('OWNER_APPROVED', 'Owner Approved'),
        ('NOMINEE_APPROVED', 'Nominee Approved'),
        ('BOTH_APPROVED', 'Both Approved'),
        ('AI_PROCESSING', 'AI Processing'),
        ('TAHSILDAR_REVIEW', 'Tahsildar Review'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]
    
    REASON_CHOICES = [
        ('SALE', 'Sale'),
        ('INHERITANCE', 'Inheritance'),
        ('CORRECTION', 'Correction'),
        ('GIFT', 'Gift'),
        ('COURT_ORDER', 'Court Order'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    land_parcel = models.ForeignKey(LandParcel, on_delete=models.CASCADE)
    mutation_reason = models.CharField(max_length=20, choices=REASON_CHOICES)
    
    # Supporting documents
    sale_deed = models.FileField(upload_to='documents/sale_deeds/', null=True, blank=True)
    inheritance_certificate = models.FileField(upload_to='documents/inheritance_certificates/', null=True, blank=True)
    court_order = models.FileField(upload_to='documents/court_orders/', null=True, blank=True)
    other_documents = models.FileField(upload_to='documents/other_mutation_docs/', null=True, blank=True)
    
    # Status tracking
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default='PENDING_CONSENT')
    initiated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='mutation_requests')
    initiated_at = models.DateTimeField(auto_now_add=True)
    
    # Dual consent tracking - MANDATORY
    owner_consent = models.BooleanField(default=False)
    owner_consent_at = models.DateTimeField(null=True, blank=True)
    nominee_consent = models.BooleanField(default=False)
    nominee_consent_at = models.DateTimeField(null=True, blank=True)
    
    # AI risk assessment
    ai_risk_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    ai_risk_factors = models.JSONField(default=dict, blank=True)
    ai_processed_at = models.DateTimeField(null=True, blank=True)
    
    # Approval tracking
    tahsildar_approved = models.BooleanField(default=False)
    tahsildar_approved_at = models.DateTimeField(null=True, blank=True)
    tahsildar_remarks = models.TextField(blank=True)
    
    # Remarks
    rejection_reason = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-initiated_at']
    
    def __str__(self):
        return f"Mutation {self.id} - {self.land_parcel.ulpid} - {self.status}"
    
    @property
    def both_consented(self):
        return self.owner_consent and self.nominee_consent


class BlockingRequest(models.Model):
    """Land record blocking request - anti-silent abuse feature"""
    
    STATUS_CHOICES = [
        ('PROPOSED', 'Proposed'),
        ('OWNER_ACKNOWLEDGED', 'Owner Acknowledged'),
        ('NOMINEE_ACKNOWLEDGED', 'Nominee Acknowledged'),
        ('OWNER_CONTESTED', 'Owner Contested'),
        ('NOMINEE_CONTESTED', 'Nominee Contested'),
        ('RDO_REVIEW', 'RDO Review'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]
    
    REASON_CHOICES = [
        ('COURT_CASE', 'Court Case'),
        ('DISPUTE', 'Dispute'),
        ('GOVT_ORDER', 'Government Order'),
        ('FRAUD_INVESTIGATION', 'Fraud Investigation'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    land_parcel = models.ForeignKey(LandParcel, on_delete=models.CASCADE)
    blocking_reason = models.CharField(max_length=20, choices=REASON_CHOICES)
    written_justification = models.TextField()
    legal_reference_number = models.CharField(max_length=100, blank=True)
    
    # Supporting documents
    court_order = models.FileField(upload_to='documents/blocking_court_orders/', null=True, blank=True)
    dispute_documentation = models.FileField(upload_to='documents/dispute_docs/', null=True, blank=True)
    
    # Status tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PROPOSED')
    initiated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='blocking_requests')
    initiated_at = models.DateTimeField(auto_now_add=True)
    
    # Owner/nominee responses
    owner_acknowledged = models.BooleanField(default=False)
    owner_acknowledged_at = models.DateTimeField(null=True, blank=True)
    owner_contested = models.BooleanField(default=False)
    owner_contested_at = models.DateTimeField(null=True, blank=True)
    
    nominee_acknowledged = models.BooleanField(default=False)
    nominee_acknowledged_at = models.DateTimeField(null=True, blank=True)
    nominee_contested = models.BooleanField(default=False)
    nominee_contested_at = models.DateTimeField(null=True, blank=True)
    
    # RDO review
    rdo_approved = models.BooleanField(default=False)
    rdo_approved_at = models.DateTimeField(null=True, blank=True)
    rdo_remarks = models.TextField(blank=True)
    
    # Remarks
    rejection_reason = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-initiated_at']
    
    def __str__(self):
        return f"Blocking {self.id} - {self.land_parcel.ulpid} - {self.status}"


class SaleInheritanceRequest(models.Model):
    """Sale or inheritance transaction request"""
    
    TRANSACTION_TYPES = [
        ('SALE', 'Sale'),
        ('INHERITANCE', 'Inheritance'),
    ]
    
    STATUS_CHOICES = [
        ('PENDING_CONSENT', 'Pending Consent'),
        ('OWNER_APPROVED', 'Owner Approved'),
        ('NOMINEE_APPROVED', 'Nominee Approved'),
        ('BOTH_APPROVED', 'Both Approved'),
        ('DOCUMENT_VERIFICATION', 'Document Verification'),
        ('TAHSILDAR_REVIEW', 'Tahsildar Review'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    land_parcel = models.ForeignKey(LandParcel, on_delete=models.CASCADE)
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    
    # Transaction details
    buyer_name = models.CharField(max_length=200, blank=True)  # For sale
    buyer_mobile = models.CharField(max_length=20, blank=True)  # For sale
    heir_name = models.CharField(max_length=200, blank=True)  # For inheritance
    heir_relation = models.CharField(max_length=100, blank=True)  # For inheritance
    transaction_amount = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)  # For sale
    
    # Documents
    deed_document = models.FileField(upload_to='documents/deeds/')
    supporting_documents = models.FileField(upload_to='documents/sale_inheritance_supporting/', null=True, blank=True)
    
    # Status tracking
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default='PENDING_CONSENT')
    initiated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='sale_inheritance_requests')
    initiated_at = models.DateTimeField(auto_now_add=True)
    
    # Consent tracking
    owner_consent = models.BooleanField(default=False)
    owner_consent_at = models.DateTimeField(null=True, blank=True)
    nominee_consent = models.BooleanField(default=False)
    nominee_consent_at = models.DateTimeField(null=True, blank=True)
    
    # Document verification
    documents_verified = models.BooleanField(default=False)
    documents_verified_at = models.DateTimeField(null=True, blank=True)
    verification_remarks = models.TextField(blank=True)
    
    # Approval
    tahsildar_approved = models.BooleanField(default=False)
    tahsildar_approved_at = models.DateTimeField(null=True, blank=True)
    tahsildar_remarks = models.TextField(blank=True)
    
    # Remarks
    rejection_reason = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-initiated_at']
    
    def __str__(self):
        return f"{self.transaction_type} {self.id} - {self.land_parcel.ulpid} - {self.status}"
    
    @property
    def both_consented(self):
        return self.owner_consent and self.nominee_consent


class ConsentResponse(models.Model):
    """Track consent responses from owners and nominees"""
    
    RESPONSE_TYPES = [
        ('APPROVE', 'Approve'),
        ('REJECT', 'Reject'),
        ('ACKNOWLEDGE', 'Acknowledge'),
        ('CONTEST', 'Contest'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    request_type = models.CharField(max_length=20)  # 'mutation', 'blocking', 'sale', 'inheritance'
    request_id = models.UUIDField()
    response_type = models.CharField(max_length=20, choices=RESPONSE_TYPES)
    
    # Response details
    response_message = models.TextField(blank=True)
    responded_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    
    # Verification
    otp_verified = models.BooleanField(default=False)
    otp_verified_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-responded_at']
        unique_together = ['user', 'request_type', 'request_id']
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.response_type} - {self.request_type} {self.request_id}"


# Legacy models for backward compatibility
class AssistedDigitizationRequest(models.Model):
    """
    Legacy Assisted Digitization Workflow
    Kept for backward compatibility
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    request_number = models.CharField(max_length=20, unique=True, db_index=True)
    
    # Request details
    land_parcel = models.ForeignKey(
        LandParcel, 
        on_delete=models.CASCADE, 
        related_name='legacy_digitization_requests'
    )
    
    # Requester information
    requested_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='legacy_digitization_requests'
    )
    requester_designation = models.CharField(max_length=100)
    
    # Source documents
    source_documents = models.JSONField(default=list)
    physical_documents_received = models.BooleanField(default=False)
    document_receipt_date = models.DateField(null=True, blank=True)
    
    # Verification levels
    vro_verification_status = models.CharField(
        max_length=30,
        choices=[
            ('PENDING', 'Pending'),
            ('IN_PROGRESS', 'In Progress'),
            ('VERIFIED', 'Verified'),
            ('REJECTED', 'Rejected')
        ],
        default='PENDING'
    )
    
    tahsildar_verification_status = models.CharField(
        max_length=30,
        choices=[
            ('PENDING', 'Pending'),
            ('IN_PROGRESS', 'In Progress'),
            ('APPROVED', 'Approved'),
            ('REJECTED', 'Rejected')
        ],
        default='PENDING'
    )
    
    # Status tracking
    status = models.CharField(
        max_length=30,
        choices=[
            ('PENDING', 'Pending'),
            ('VRO_VERIFIED', 'VRO Verified'),
            ('TAHSILDAR_APPROVED', 'Tahsildar Approved'),
            ('COMPLETED', 'Completed'),
            ('REJECTED', 'Rejected')
        ],
        default='PENDING'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Legacy Digitization {self.request_number} - {self.status}"
