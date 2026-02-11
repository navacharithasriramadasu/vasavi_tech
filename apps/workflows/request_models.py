"""
Request Models for ILRS Core Flows
Implements MutationRequest, BlockingRequest, SaleRequest, InheritanceRequest
"""

import uuid
from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from apps.authentication.models import User
from apps.land_registry.models import LandParcel


class MutationRequest(models.Model):
    """
    Mutation Request Workflow - CRITICAL FLOW
    STRICT: No mutation without owner + nominee consent
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    request_number = models.CharField(max_length=20, unique=True, db_index=True)
    
    # Land parcel details
    land_parcel = models.ForeignKey(
        LandParcel, 
        on_delete=models.PROTECT, 
        related_name='mutation_requests'
    )
    ulpid = models.CharField(max_length=50, db_index=True)
    
    # Initiating officer
    initiated_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='initiated_mutations'
    )
    initiator_designation = models.CharField(max_length=100)
    
    # Mutation details
    mutation_type = models.CharField(
        max_length=30,
        choices=[
            ('SALE', 'Sale'),
            ('INHERITANCE', 'Inheritance'),
            ('GIFT', 'Gift'),
            ('PARTITION', 'Partition'),
            ('COURT_ORDER', 'Court Order'),
            ('GOVERNMENT_ACQUISITION', 'Government Acquisition'),
        ]
    )
    
    # Parties involved
    current_owner = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='outgoing_mutations'
    )
    proposed_owner = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='incoming_mutations'
    )
    
    # Consent tracking
    owner_consent_status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('APPROVED', 'Approved'),
            ('REJECTED', 'Rejected'),
            ('NO_RESPONSE', 'No Response'),
        ],
        default='PENDING'
    )
    owner_consent_date = models.DateTimeField(null=True, blank=True)
    owner_consent_method = models.CharField(
        max_length=20,
        choices=[
            ('SMS', 'SMS'),
            ('IVR', 'IVR'),
            ('USSD', 'USSD'),
            ('WEB', 'Web'),
            ('IN_PERSON', 'In Person'),
        ],
        null=True, blank=True
    )
    
    nominee_consent_status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('APPROVED', 'Approved'),
            ('REJECTED', 'Rejected'),
            ('NO_RESPONSE', 'No Response'),
            ('NOT_APPLICABLE', 'Not Applicable'),
        ],
        default='PENDING'
    )
    nominee_consent_date = models.DateTimeField(null=True, blank=True)
    nominee_consent_method = models.CharField(
        max_length=20,
        choices=[
            ('SMS', 'SMS'),
            ('IVR', 'IVR'),
            ('USSD', 'USSD'),
            ('WEB', 'Web'),
            ('IN_PERSON', 'In Person'),
        ],
        null=True, blank=True
    )
    
    # AI Risk Analysis
    ai_risk_score = models.DecimalField(
        max_digits=5, 
        decimal_places=4, 
        null=True, 
        blank=True
    )
    ai_risk_factors = models.JSONField(default=list)
    ai_analysis_date = models.DateTimeField(null=True, blank=True)
    
    # Human approval
    tahsildar_approval_status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('APPROVED', 'Approved'),
            ('REJECTED', 'Rejected'),
            ('ESCALATED', 'Escalated'),
        ],
        default='PENDING'
    )
    tahsildar_approved_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='tahsildar_mutations',
        null=True, blank=True
    )
    tahsildar_approval_date = models.DateTimeField(null=True, blank=True)
    tahsildar_remarks = models.TextField(null=True, blank=True)
    
    # Final status
    overall_status = models.CharField(
        max_length=30,
        choices=[
            ('INITIATED', 'Initiated'),
            ('CONSENT_PENDING', 'Consent Pending'),
            ('CONSENT_RECEIVED', 'Consent Received'),
            ('AI_ANALYSIS', 'AI Analysis'),
            ('HUMAN_REVIEW', 'Human Review'),
            ('APPROVED', 'Approved'),
            ('REJECTED', 'Rejected'),
            ('AUTO_HOLD', 'Auto Hold'),
            ('ESCALATED', 'Escalated'),
        ],
        default='INITIATED'
    )
    
    # Documents
    supporting_documents = models.JSONField(default=list)
    document_verification_status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('VERIFIED', 'Verified'),
            ('FAKE_DETECTED', 'Fake Detected'),
            ('REQUIRES_REVIEW', 'Requires Review'),
        ],
        default='PENDING'
    )
    
    # Communication logs
    communication_log = models.JSONField(default=list)
    alerts_sent = models.JSONField(default=list)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    consent_timeout = models.DateTimeField(null=True, blank=True)
    completion_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'mutation_requests'
        verbose_name = _('Mutation Request')
        verbose_name_plural = _('Mutation Requests')
        indexes = [
            models.Index(fields=['request_number']),
            models.Index(fields=['ulpid']),
            models.Index(fields=['current_owner']),
            models.Index(fields=['proposed_owner']),
            models.Index(fields=['overall_status']),
            models.Index(fields=['created_at']),
            models.Index(fields=['consent_timeout']),
        ]
    
    def __str__(self):
        return f"Mutation {self.request_number} - {self.ulpid}"
    
    def generate_request_number(self):
        """Generate unique request number"""
        import datetime
        year = datetime.datetime.now().year
        sequence = MutationRequest.objects.filter(
            created_at__year=year
        ).count() + 1
        return f"MUT-{year}-{sequence:06d}"
    
    def save(self, *args, **kwargs):
        if not self.request_number:
            self.request_number = self.generate_request_number()
        if self.land_parcel:
            self.ulpid = self.land_parcel.ulpid
        super().save(*args, **kwargs)


class BlockingRequest(models.Model):
    """
    Record Blocking/Freezing Request - ANTI-SILENT ABUSE
    Blocking cannot be applied silently or retroactively
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    request_number = models.CharField(max_length=20, unique=True, db_index=True)
    
    # Land parcel details
    land_parcel = models.ForeignKey(
        LandParcel, 
        on_delete=models.PROTECT, 
        related_name='blocking_requests'
    )
    ulpid = models.CharField(max_length=50, db_index=True)
    
    # Initiating officer
    initiated_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='initiated_blocks'
    )
    initiator_designation = models.CharField(max_length=100)
    
    # Blocking details
    blocking_type = models.CharField(
        max_length=30,
        choices=[
            ('COURT_ORDER', 'Court Order'),
            ('GOVERNMENT_ORDER', 'Government Order'),
            ('DISPUTE', 'Under Dispute'),
            ('LITIGATION', 'Under Litigation'),
            ('FRAUD_INVESTIGATION', 'Fraud Investigation'),
            ('ACQUISITION', 'Acquisition Process'),
        ]
    )
    
    # Mandatory justification
    blocking_reason = models.TextField()
    legal_reference = models.CharField(max_length=200)
    court_order_number = models.CharField(max_length=100, null=True, blank=True)
    government_order_number = models.CharField(max_length=100, null=True, blank=True)
    
    # Supporting documents
    supporting_documents = models.JSONField(default=list)
    document_verification_status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('VERIFIED', 'Verified'),
            ('FAKE_DETECTED', 'Fake Detected'),
            ('REQUIRES_REVIEW', 'Requires Review'),
        ],
        default='PENDING'
    )
    
    # Owner notification and response
    owner_notified = models.BooleanField(default=False)
    owner_notification_date = models.DateTimeField(null=True, blank=True)
    owner_response = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('ACKNOWLEDGED', 'Acknowledged'),
            ('CONTESTED', 'Contested'),
            ('NO_RESPONSE', 'No Response'),
        ],
        default='PENDING'
    )
    owner_response_date = models.DateTimeField(null=True, blank=True)
    owner_contestation_reason = models.TextField(null=True, blank=True)
    
    # Nominee notification and response
    nominee_notified = models.BooleanField(default=False)
    nominee_notification_date = models.DateTimeField(null=True, blank=True)
    nominee_response = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('ACKNOWLEDGED', 'Acknowledged'),
            ('CONTESTED', 'Contested'),
            ('NO_RESPONSE', 'No Response'),
            ('NOT_APPLICABLE', 'Not Applicable'),
        ],
        default='PENDING'
    )
    nominee_response_date = models.DateTimeField(null=True, blank=True)
    
    # Escalation
    is_contested = models.BooleanField(default=False)
    escalated_to_rdo = models.BooleanField(default=False)
    rdo_approval_status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('APPROVED', 'Approved'),
            ('REJECTED', 'Rejected'),
        ],
        default='PENDING'
    )
    rdo_approved_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='rdo_blocks',
        null=True, blank=True
    )
    rdo_approval_date = models.DateTimeField(null=True, blank=True)
    rdo_remarks = models.TextField(null=True, blank=True)
    
    # Final status
    overall_status = models.CharField(
        max_length=30,
        choices=[
            ('INITIATED', 'Initiated'),
            ('NOTIFICATION_SENT', 'Notification Sent'),
            ('CONTESTED', 'Contested'),
            ('ESCALATED', 'Escalated'),
            ('APPROVED', 'Approved'),
            ('REJECTED', 'Rejected'),
            ('WITHDRAWN', 'Withdrawn'),
        ],
        default='INITIATED'
    )
    
    # Communication logs
    communication_log = models.JSONField(default=list)
    alerts_sent = models.JSONField(default=list)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    response_timeout = models.DateTimeField(null=True, blank=True)
    completion_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'blocking_requests'
        verbose_name = _('Blocking Request')
        verbose_name_plural = _('Blocking Requests')
        indexes = [
            models.Index(fields=['request_number']),
            models.Index(fields=['ulpid']),
            models.Index(fields=['initiated_by']),
            models.Index(fields=['overall_status']),
            models.Index(fields=['created_at']),
            models.Index(fields=['response_timeout']),
        ]
    
    def __str__(self):
        return f"Block {self.request_number} - {self.ulpid}"
    
    def generate_request_number(self):
        """Generate unique request number"""
        import datetime
        year = datetime.datetime.now().year
        sequence = BlockingRequest.objects.filter(
            created_at__year=year
        ).count() + 1
        return f"BLK-{year}-{sequence:06d}"
    
    def save(self, *args, **kwargs):
        if not self.request_number:
            self.request_number = self.generate_request_number()
        if self.land_parcel:
            self.ulpid = self.land_parcel.ulpid
        super().save(*args, **kwargs)


class SaleRequest(models.Model):
    """
    Sale Request Workflow
    Handles voluntary land sales with proper verification
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    request_number = models.CharField(max_length=20, unique=True, db_index=True)
    
    # Land parcel details
    land_parcel = models.ForeignKey(
        LandParcel, 
        on_delete=models.PROTECT, 
        related_name='sale_requests'
    )
    ulpid = models.CharField(max_length=50, db_index=True)
    
    # Parties
    seller = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='sales_made'
    )
    buyer = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='purchases_made'
    )
    
    # Sale details
    sale_price = models.DecimalField(max_digits=15, decimal_places=2)
    sale_agreement_date = models.DateField()
    proposed_registration_date = models.DateField()
    
    # Documents
    sale_agreement_document = models.JSONField(default=dict)
    payment_proof_document = models.JSONField(default=dict)
    ownership_documents = models.JSONField(default=list)
    
    # Verification status
    document_verification_status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('VERIFIED', 'Verified'),
            ('FAKE_DETECTED', 'Fake Detected'),
            ('REQUIRES_REVIEW', 'Requires Review'),
        ],
        default='PENDING'
    )
    
    # Consent tracking
    seller_consent_status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('CONFIRMED', 'Confirmed'),
            ('WITHDRAWN', 'Withdrawn'),
        ],
        default='PENDING'
    )
    buyer_consent_status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('CONFIRMED', 'Confirmed'),
            ('WITHDRAWN', 'Withdrawn'),
        ],
        default='PENDING'
    )
    
    # Approval workflow
    vro_verification_status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('VERIFIED', 'Verified'),
            ('REJECTED', 'Rejected'),
        ],
        default='PENDING'
    )
    tahsildar_approval_status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('APPROVED', 'Approved'),
            ('REJECTED', 'Rejected'),
        ],
        default='PENDING'
    )
    
    # Overall status
    overall_status = models.CharField(
        max_length=30,
        choices=[
            ('INITIATED', 'Initiated'),
            ('DOCUMENT_VERIFICATION', 'Document Verification'),
            ('CONSENT_CONFIRMATION', 'Consent Confirmation'),
            ('OFFICER_REVIEW', 'Officer Review'),
            ('APPROVED', 'Approved'),
            ('REJECTED', 'Rejected'),
            ('WITHDRAWN', 'Withdrawn'),
        ],
        default='INITIATED'
    )
    
    # AI Risk Analysis
    ai_risk_score = models.DecimalField(
        max_digits=5, 
        decimal_places=4, 
        null=True, 
        blank=True
    )
    ai_risk_factors = models.JSONField(default=list)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completion_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'sale_requests'
        verbose_name = _('Sale Request')
        verbose_name_plural = _('Sale Requests')
        indexes = [
            models.Index(fields=['request_number']),
            models.Index(fields=['ulpid']),
            models.Index(fields=['seller']),
            models.Index(fields=['buyer']),
            models.Index(fields=['overall_status']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"Sale {self.request_number} - {self.ulpid}"
    
    def generate_request_number(self):
        """Generate unique request number"""
        import datetime
        year = datetime.datetime.now().year
        sequence = SaleRequest.objects.filter(
            created_at__year=year
        ).count() + 1
        return f"SALE-{year}-{sequence:06d}"
    
    def save(self, *args, **kwargs):
        if not self.request_number:
            self.request_number = self.generate_request_number()
        if self.land_parcel:
            self.ulpid = self.land_parcel.ulpid
        super().save(*args, **kwargs)


class InheritanceRequest(models.Model):
    """
    Inheritance Request Workflow
    Handles land inheritance with legal heir verification
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    request_number = models.CharField(max_length=20, unique=True, db_index=True)
    
    # Land parcel details
    land_parcel = models.ForeignKey(
        LandParcel, 
        on_delete=models.PROTECT, 
        related_name='inheritance_requests'
    )
    ulpid = models.CharField(max_length=50, db_index=True)
    
    # Deceased owner
    deceased_owner = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='inherited_land'
    )
    date_of_death = models.DateField()
    death_certificate_document = models.JSONField(default=dict)
    
    # Legal heirs
    legal_heirs = models.JSONField(default=list)
    heir_verification_status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('VERIFIED', 'Verified'),
            ('REJECTED', 'Rejected'),
            ('REQUIRES_MORE_DOCS', 'Requires More Documents'),
        ],
        default='PENDING'
    )
    
    # Inheritance documents
    legal_heir_certificate = models.JSONField(default=dict)
    succession_certificate = models.JSONField(default=dict)
    no_objection_certificates = models.JSONField(default=list)
    
    # Document verification
    document_verification_status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('VERIFIED', 'Verified'),
            ('FAKE_DETECTED', 'Fake Detected'),
            ('REQUIRES_REVIEW', 'Requires Review'),
        ],
        default='PENDING'
    )
    
    # Consent from all legal heirs
    heir_consents = models.JSONField(default=dict)
    all_heirs_consented = models.BooleanField(default=False)
    
    # Approval workflow
    vro_verification_status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('VERIFIED', 'Verified'),
            ('REJECTED', 'Rejected'),
        ],
        default='PENDING'
    )
    tahsildar_approval_status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('APPROVED', 'Approved'),
            ('REJECTED', 'Rejected'),
        ],
        default='PENDING'
    )
    
    # Overall status
    overall_status = models.CharField(
        max_length=30,
        choices=[
            ('INITIATED', 'Initiated'),
            ('HEIR_VERIFICATION', 'Heir Verification'),
            ('DOCUMENT_VERIFICATION', 'Document Verification'),
            ('CONSENT_COLLECTION', 'Consent Collection'),
            ('OFFICER_REVIEW', 'Officer Review'),
            ('APPROVED', 'Approved'),
            ('REJECTED', 'Rejected'),
        ],
        default='INITIATED'
    )
    
    # AI Risk Analysis
    ai_risk_score = models.DecimalField(
        max_digits=5, 
        decimal_places=4, 
        null=True, 
        blank=True
    )
    ai_risk_factors = models.JSONField(default=list)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completion_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'inheritance_requests'
        verbose_name = _('Inheritance Request')
        verbose_name_plural = _('Inheritance Requests')
        indexes = [
            models.Index(fields=['request_number']),
            models.Index(fields=['ulpid']),
            models.Index(fields=['deceased_owner']),
            models.Index(fields=['overall_status']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"Inheritance {self.request_number} - {self.ulpid}"
    
    def generate_request_number(self):
        """Generate unique request number"""
        import datetime
        year = datetime.datetime.now().year
        sequence = InheritanceRequest.objects.filter(
            created_at__year=year
        ).count() + 1
        return f"INH-{year}-{sequence:06d}"
    
    def save(self, *args, **kwargs):
        if not self.request_number:
            self.request_number = self.generate_request_number()
        if self.land_parcel:
            self.ulpid = self.land_parcel.ulpid
        super().save(*args, **kwargs)


class ConsentRecord(models.Model):
    """
    Immutable consent records for all requests
    Tracks every consent action with full audit trail
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Reference to request
    request_type = models.CharField(
        max_length=20,
        choices=[
            ('MUTATION', 'Mutation'),
            ('BLOCKING', 'Blocking'),
            ('SALE', 'Sale'),
            ('INHERITANCE', 'Inheritance'),
        ]
    )
    request_id = models.UUIDField()
    request_number = models.CharField(max_length=20)
    ulpid = models.CharField(max_length=50)
    
    # Consent details
    consenting_user = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='consent_records'
    )
    user_role = models.CharField(
        max_length=20,
        choices=[
            ('OWNER', 'Owner'),
            ('NOMINEE', 'Nominee'),
            ('HEIR', 'Legal Heir'),
            ('BUYER', 'Buyer'),
            ('SELLER', 'Seller'),
        ]
    )
    consent_status = models.CharField(
        max_length=20,
        choices=[
            ('APPROVED', 'Approved'),
            ('REJECTED', 'Rejected'),
            ('ACKNOWLEDGED', 'Acknowledged'),
            ('CONTESTED', 'Contested'),
        ]
    )
    
    # Consent method
    consent_method = models.CharField(
        max_length=20,
        choices=[
            ('SMS', 'SMS'),
            ('IVR', 'IVR'),
            ('USSD', 'USSD'),
            ('WEB', 'Web'),
            ('IN_PERSON', 'In Person'),
            ('PAPER', 'Paper Form'),
        ]
    )
    
    # Communication details
    mobile_number = models.CharField(max_length=15)
    consent_message = models.TextField()
    consent_response = models.TextField(null=True, blank=True)
    
    # Timestamps
    consent_timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    
    # Verification
    is_verified = models.BooleanField(default=False)
    verification_method = models.CharField(
        max_length=20,
        choices=[
            ('OTP', 'OTP'),
            ('VOICE', 'Voice'),
            ('SIGNATURE', 'Signature'),
            ('BIOMETRIC', 'Biometric'),
        ],
        null=True, blank=True
    )
    verification_code = models.CharField(max_length=50, null=True, blank=True)
    
    # Geographic location
    consent_location = models.JSONField(default=dict)
    
    class Meta:
        db_table = 'consent_records'
        verbose_name = _('Consent Record')
        verbose_name_plural = _('Consent Records')
        indexes = [
            models.Index(fields=['request_type', 'request_id']),
            models.Index(fields=['consenting_user']),
            models.Index(fields=['ulpid']),
            models.Index(fields=['consent_timestamp']),
            models.Index(fields=['consent_status']),
        ]
        unique_together = ['request_type', 'request_id', 'consenting_user', 'user_role']
    
    def __str__(self):
        return f"Consent {self.consent_status} by {self.user_role} for {self.request_number}"
