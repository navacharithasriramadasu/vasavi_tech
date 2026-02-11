"""
Land Registry Models for Intelligent Land Registry System
Defines land parcels, ULPID, ownership, and jurisdiction hierarchy
"""

import uuid
import json
from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator, RegexValidator
from django.utils.translation import gettext_lazy as _
from django.conf import settings
# Temporarily comment out GIS imports for Windows compatibility
# from django.contrib.gis.db import models as gis_models
# from django.contrib.gis.geos import Polygon, Point
from cryptography.fernet import Fernet

from apps.authentication.models import User, NomineeRelationship


class State(models.Model):
    """Indian State model"""
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=2, unique=True)  # AP, TS, etc.
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'states'
        verbose_name = _('State')
        verbose_name_plural = _('States')
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class District(models.Model):
    """District model"""
    state = models.ForeignKey(State, on_delete=models.PROTECT, related_name='districts')
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=3)  # District code within state
    
    class Meta:
        db_table = 'districts'
        verbose_name = _('District')
        verbose_name_plural = _('Districts')
        unique_together = ['state', 'code']
        ordering = ['state', 'name']
    
    def __str__(self):
        return f"{self.name}, {self.state.name}"


class RevenueDivision(models.Model):
    """Revenue Division model"""
    district = models.ForeignKey(District, on_delete=models.PROTECT, related_name='revenue_divisions')
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=3)
    
    class Meta:
        db_table = 'revenue_divisions'
        verbose_name = _('Revenue Division')
        verbose_name_plural = _('Revenue Divisions')
        unique_together = ['district', 'code']
        ordering = ['district', 'name']
    
    def __str__(self):
        return f"{self.name}, {self.district.name}"


class Taluk(models.Model):
    """Taluk/Mandal model"""
    revenue_division = models.ForeignKey(RevenueDivision, on_delete=models.PROTECT, related_name='taluks')
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=3)
    
    class Meta:
        db_table = 'taluks'
        verbose_name = _('Taluk')
        verbose_name_plural = _('Taluks')
        unique_together = ['revenue_division', 'code']
        ordering = ['revenue_division', 'name']
    
    def __str__(self):
        return f"{self.name}, {self.revenue_division.name}"


class Village(models.Model):
    """Village model"""
    taluk = models.ForeignKey(Taluk, on_delete=models.PROTECT, related_name='villages')
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=4)
    pincode = models.CharField(
        max_length=6,
        validators=[RegexValidator(r'^\d{6}$', 'PIN code must be 6 digits')]
    )
    
    class Meta:
        db_table = 'villages'
        verbose_name = _('Village')
        verbose_name_plural = _('Villages')
        unique_together = ['taluk', 'code']
        ordering = ['taluk', 'name']
    
    def __str__(self):
        return f"{self.name}, {self.taluk.name}"


class SurveyNumber(models.Model):
    """Survey Number model"""
    village = models.ForeignKey(Village, on_delete=models.PROTECT, related_name='survey_numbers')
    survey_number = models.CharField(max_length=20)
    subdivision = models.CharField(max_length=10, null=True, blank=True)
    
    # Geospatial data
    total_area = models.DecimalField(
        max_digits=12, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )  # in square meters
    # Geospatial data (temporarily using regular fields for Windows compatibility)
    # geometry = gis_models.PolygonField(null=True, blank=True)
    # centroid = gis_models.PointField(null=True, blank=True)
    geometry = models.TextField(null=True, blank=True)  # Store as JSON string temporarily
    centroid = models.TextField(null=True, blank=True)  # Store as JSON string temporarily
    
    # Classification
    land_classification = models.CharField(
        max_length=50,
        choices=[
            ('AGRICULTURAL', 'Agricultural Land'),
            ('RESIDENTIAL', 'Residential Land'),
            ('COMMERCIAL', 'Commercial Land'),
            ('INDUSTRIAL', 'Industrial Land'),
            ('GOVERNMENT', 'Government Land'),
            ('WASTE', 'Waste Land'),
            ('FOREST', 'Forest Land'),
            ('WATER_BODY', 'Water Body'),
        ],
        default='AGRICULTURAL'
    )
    
    # Soil and terrain information
    soil_type = models.CharField(max_length=50, null=True, blank=True)
    irrigation_source = models.CharField(max_length=50, null=True, blank=True)
    
    class Meta:
        db_table = 'survey_numbers'
        verbose_name = _('Survey Number')
        verbose_name_plural = _('Survey Numbers')
        unique_together = ['village', 'survey_number', 'subdivision']
        ordering = ['village', 'survey_number']
        indexes = [
            models.Index(fields=['village', 'survey_number']),
            models.Index(fields=['land_classification']),
        ]
    
    def __str__(self):
        if self.subdivision:
            return f"Survey No. {self.survey_number}/{self.subdivision}, {self.village.name}"
        return f"Survey No. {self.survey_number}, {self.village.name}"


class LandParcel(models.Model):
    """
    Main Land Parcel model with Unique Land Parcel ID (ULPID)
    This is the core entity of the land registry system
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ulpid = models.CharField(max_length=50, unique=True, db_index=True)
    
    # Basic information
    survey_number = models.ForeignKey(
        SurveyNumber, 
        on_delete=models.PROTECT, 
        related_name='land_parcels'
    )
    parcel_number = models.CharField(max_length=10)  # Sub-division within survey
    
    # Physical characteristics
    area = models.DecimalField(
        max_digits=12, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )  # in square meters
    extent_north = models.DecimalField(max_digits=12, decimal_places=8, null=True, blank=True)
    extent_south = models.DecimalField(max_digits=12, decimal_places=8, null=True, blank=True)
    extent_east = models.DecimalField(max_digits=12, decimal_places=8, null=True, blank=True)
    extent_west = models.DecimalField(max_digits=12, decimal_places=8, null=True, blank=True)
    
    # Geospatial data (temporarily using regular fields for Windows compatibility)
    # geometry = gis_models.PolygonField(null=True, blank=True)
    # centroid = gis_models.PointField(null=True, blank=True)
    geometry = models.TextField(null=True, blank=True)  # Store as JSON string temporarily
    centroid = models.TextField(null=True, blank=True)  # Store as JSON string temporarily
    
    # Ownership information
    current_owner = models.ForeignKey(
        User, 
        on_delete=models.PROTECT, 
        related_name='owned_land_parcels'
    )
    ownership_type = models.CharField(
        max_length=20,
        choices=[
            ('INDIVIDUAL', 'Individual'),
            ('JOINT', 'Joint Family'),
            ('COMPANY', 'Company'),
            ('TRUST', 'Trust'),
            ('GOVERNMENT', 'Government'),
        ],
        default='INDIVIDUAL'
    )
    ownership_percentage = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=Decimal('100.00')
    )
    
    # Encrypted sensitive information
    enc_market_value = models.TextField(null=True, blank=True)  # Encrypted market value
    enc_guideline_value = models.TextField(null=True, blank=True)  # Encrypted guideline value
    
    # Status and flags
    is_active = models.BooleanField(default=True)
    is_blocked = models.BooleanField(default=False)
    is_disputed = models.BooleanField(default=False)
    is_under_litigation = models.BooleanField(default=False)
    
    # Verification status
    is_digitized = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    verification_level = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('VRO_VERIFIED', 'VRO Verified'),
            ('TAHSILDAR_VERIFIED', 'Tahsildar Verified'),
            ('RDO_VERIFIED', 'RDO Verified'),
            ('FINAL_VERIFIED', 'Final Verification'),
        ],
        default='PENDING'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_mutation_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'land_parcels'
        verbose_name = _('Land Parcel')
        verbose_name_plural = _('Land Parcels')
        unique_together = ['survey_number', 'parcel_number']
        indexes = [
            models.Index(fields=['ulpid']),
            models.Index(fields=['current_owner']),
            models.Index(fields=['is_active', 'is_blocked']),
            models.Index(fields=['verification_level']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.ulpid} - {self.current_owner.get_full_name()}"
    
    def save(self, *args, **kwargs):
        """Generate ULPID if not exists and encrypt sensitive data"""
        if not self.ulpid:
            self.ulpid = self.generate_ulpid()
        
        # Encrypt sensitive financial data
        if hasattr(self, '_market_value'):
            self.enc_market_value = self._encrypt_value(self._market_value)
        if hasattr(self, '_guideline_value'):
            self.enc_guideline_value = self._encrypt_value(self._guideline_value)
        
        super().save(*args, **kwargs)
    
    def generate_ulpid(self):
        """Generate Unique Land Parcel ID"""
        village = self.survey_number.village
        taluk = village.taluk
        revenue_division = taluk.revenue_division
        district = revenue_division.district
        state = district.state
        
        # Format: STATE-DIST-RD-TALUK-VILL-SURVEY-PARCEL-SEQ
        return f"{state.code}-{district.code}-{revenue_division.code}-{taluk.code}-{village.code}-{self.survey_number.survey_number}-{self.parcel_number}-{uuid.uuid4().hex[:8].upper()}"
    
    def _encrypt_value(self, value):
        """Encrypt financial values"""
        if value is None:
            return None
        f = Fernet(settings.FIELD_ENCRYPTION_KEY)
        return f.encrypt(str(value).encode()).decode()
    
    def get_market_value(self):
        """Get decrypted market value"""
        if not self.enc_market_value:
            return None
        f = Fernet(settings.FIELD_ENCRYPTION_KEY)
        return Decimal(f.decrypt(self.enc_market_value.encode()).decode())
    
    def get_guideline_value(self):
        """Get decrypted guideline value"""
        if not self.enc_guideline_value:
            return None
        f = Fernet(settings.FIELD_ENCRYPTION_KEY)
        return Decimal(f.decrypt(self.enc_guideline_value.encode()).decode())
    
    def set_market_value(self, value):
        """Set market value (will be encrypted on save)"""
        self._market_value = value
    
    def set_guideline_value(self, value):
        """Set guideline value (will be encrypted on save)"""
        self._guideline_value = value
    
    def get_jurisdiction_data(self):
        """Get jurisdiction hierarchy data"""
        village = self.survey_number.village
        return {
            'state_code': village.taluk.revenue_division.district.state.code,
            'district_code': village.taluk.revenue_division.district.code,
            'revenue_division_code': village.taluk.revenue_division.code,
            'taluk_code': village.taluk.code,
            'village_code': village.code,
        }
    
    def get_active_nominees(self):
        """Get active nominees for this land parcel"""
        return NomineeRelationship.objects.filter(
            land_owner=self.current_owner,
            is_active=True,
            is_verified=True
        )


class LandOwnershipHistory(models.Model):
    """
    Historical record of land ownership changes
    Maintains immutable audit trail
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    land_parcel = models.ForeignKey(LandParcel, on_delete=models.PROTECT, related_name='ownership_history')
    
    # Ownership details
    previous_owner = models.ForeignKey(
        User, 
        on_delete=models.PROTECT, 
        related_name='previous_ownerships',
        null=True,
        blank=True
    )
    new_owner = models.ForeignKey(
        User, 
        on_delete=models.PROTECT, 
        related_name='new_ownerships'
    )
    
    # Transaction details
    transaction_status = models.CharField(
        max_length=50,
        choices=[
            ('ACTIVE', 'Active'),
            ('TRANSFERRED', 'Transferred'),
            ('INHERITED', 'Inherited'),
            ('GIFTED', 'Gifted'),
            ('SOLD', 'Sold'),
            ('MORTGAGED', 'Mortgaged'),
            ('LEASED', 'Leased'),
            ('GOVERNMENT_ACQUIRED', 'Government Acquired'),
            ('PARTITIONED', 'Partitioned'),
            ('JOINT_OWNERSHIP', 'Joint Ownership'),
            ('SUCCESSION', 'Succession'),
            ('COURT_SETTLEMENT', 'Court Settlement'),
            ('DISPUTE_RESOLVED', 'Dispute Resolved'),
            ('TAX_DEFAULT_SEIZED', 'Tax Default Seized'),
            ('ILLEGAL_TRANSFER_REVERSED', 'Illegal Transfer Reversed'),
            ('FRAUDULENT_TRANSFER_CANCELLED', 'Fraudulent Transfer Cancelled'),
            ('OWNERSHIP_UNDER_INVESTIGATION', 'Ownership Under Investigation'),
            ('BOUNDARY_DISPUTE_PENDING', 'Boundary Dispute Pending'),
            ('TITLE_DISPUTE_UNDER_REVIEW', 'Title Dispute Under Review'),
            ('ENCUMBRANCE_DISPUTE_PENDING', 'Encumbrance Dispute Pending'),
            ('INHERITANCE_DISPUTE_UNDER_LITIGATION', 'Inheritance Dispute Under Litigation'),
            ('COURT_ORDER_PENDING_IMPLEMENTATION', 'Court Order Pending Implementation'),
            ('GOVERNMENT_ACQUISITION_PENDING', 'Government Acquisition Pending'),
            ('PARTITION_DISPUTE_UNDER_MEDIATION', 'Partition Dispute Under Mediation'),
            ('JOINT_OWNERSHIP_DISPUTE', 'Joint Ownership Dispute'),
            ('SUCCESSION_CERTIFICATE_PENDING', 'Succession Certificate Pending'),
            ('GIFT_TRANSFER_UNDER_VERIFICATION', 'Gift Transfer Under Verification'),
            ('MORTGAGE_DISPUTE_UNDER_REVIEW', 'Mortgage Dispute Under Review'),
            ('LEASE_AGREEMENT_DISPUTE', 'Lease Agreement Dispute'),
            ('TAX_LIEN_DISPUTE_PENDING', 'Tax Lien Dispute Pending'),
            ('OWNERSHIP_CLARIFICATION_REQUIRED', 'Ownership Clarification Required'),
            ('BOUNDARY_SURVEY_PENDING', 'Boundary Survey Pending'),
            ('TITLE_SEARCH_IN_PROGRESS', 'Title Search In Progress'),
            ('ENCUMBRANCE_VERIFICATION_PENDING', 'Encumbrance Verification Pending'),
            ('INHERITANCE_CLAIM_UNDER_REVIEW', 'Inheritance Claim Under Review'),
            ('COURT_JUDGMENT_AWAITING_EXECUTION', 'Court Judgment Awaiting Execution'),
            ('GOVERNMENT_NOTIFICATION_PENDING', 'Government Notification Pending'),
            ('PARTITION_AGREEMENT_UNDER_DRAFTING', 'Partition Agreement Under Drafting'),
            ('JOINT_OWNERSHIP_AGREEMENT_PENDING', 'Joint Ownership Agreement Pending'),
            ('SUCCESSION_DOCUMENTS_UNDER_PROCESSING', 'Succession Documents Under Processing'),
            ('GIFT_DEED_VERIFICATION_PENDING', 'Gift Deed Verification Pending'),
            ('MORTGAGE_RELEASE_PENDING', 'Mortgage Release Pending'),
            ('LEASE_TERMINATION_DISPUTE', 'Lease Termination Dispute'),
            ('TAX_ASSESSMENT_UNDER_APPEAL', 'Tax Assessment Under Appeal'),
            ('OWNERSHIP_TRANSFER_RESTRICTION', 'Ownership Transfer Restriction'),
            ('BOUNDARY_MARKING_DISPUTE', 'Boundary Marking Dispute'),
            ('TITLE_REGISTRATION_DELAYED', 'Title Registration Delayed'),
            ('ENCUMBRANCE_CLEARANCE_PENDING', 'Encumbrance Clearance Pending'),
            ('INHERITANCE_TAX_ASSESSMENT_PENDING', 'Inheritance Tax Assessment Pending'),
            ('COURT_ORDER_ENFORCEMENT_PENDING', 'Court Order Enforcement Pending'),
            ('GOVERNMENT_COMPENSATION_PENDING', 'Government Compensation Pending'),
            ('PARTITION_EXECUTION_DELAYED', 'Partition Execution Delayed'),
            ('JOINT_OWNERSHIP_MODIFICATION_PENDING', 'Joint Ownership Modification Pending'),
            ('SUCCESSION_CERTIFICATE_ISSUANCE_DELAYED', 'Succession Certificate Issuance Delayed'),
            ('GIFT_ACCEPTANCE_UNDER_REVIEW', 'Gift Acceptance Under Review'),
            ('MORTGAGE_FORECLOSURE_PENDING', 'Mortgage Foreclosure Pending'),
            ('LEASE_RENEWAL_DISPUTE', 'Lease Renewal Dispute'),
            ('TAX_EXEMPTION_UNDER_REVIEW', 'Tax Exemption Under Review'),
            ('OWNERSHIP_DISPUTE_RESOLUTION_PENDING', 'Ownership Dispute Resolution Pending'),
            ('BOUNDARY_RESURVEY_REQUIRED', 'Boundary Resurvey Required'),
            ('TITLE_CLARIFICATION_NEEDED', 'Title Clarification Needed'),
            ('ENCUMBRANCE_DISPUTE_RESOLUTION_PENDING', 'Encumbrance Dispute Resolution Pending'),
            ('INHERITANCE_PROBATE_PENDING', 'Inheritance Probate Pending'),
            ('COURT_SUMMONS_PENDING', 'Court Summons Pending'),
            ('GOVERNMENT_ACQUISITION_OFFER_PENDING', 'Government Acquisition Offer Pending'),
            ('PARTITION_EXECUTION_UNDER_SUPERVISION', 'Partition Execution Under Supervision'),
            ('JOINT_OWNERSHIP_DISSOLUTION_PENDING', 'Joint Ownership Dissolution Pending'),
            ('SUCCESSION_LEGAL_HEIRSHIP_PENDING', 'Succession Legal Heirship Pending'),
            ('GIFT_CONDITIONAL_ACCEPTANCE_PENDING', 'Gift Conditional Acceptance Pending'),
            ('MORTGAGE_MODIFICATION_PENDING', 'Mortgage Modification Pending'),
            ('LEASE_VIOLATION_DISPUTE', 'Lease Violation Dispute'),
            ('TAX_REDUCTION_UNDER_APPEAL', 'Tax Reduction Under Appeal'),
            ('OWNERSHIP_TRANSFER_RESTRICTION_LIFTED', 'Ownership Transfer Restriction Lifted'),
            ('BOUNDARY_DISPUTE_MEDIATION_PENDING', 'Boundary Dispute Mediation Pending'),
            ('TITLE_REGISTRATION_COMPLETED', 'Title Registration Completed'),
            ('ENCUMBRANCE_FULLY_CLEARED', 'Encumbrance Fully Cleared'),
            ('INHERITANCE_SETTLEMENT_COMPLETED', 'Inheritance Settlement Completed'),
            ('COURT_ORDER_FULLY_IMPLEMENTED', 'Court Order Fully Implemented'),
            ('GOVERNMENT_ACQUISITION_COMPLETED', 'Government Acquisition Completed'),
            ('PARTITION_FULLY_EXECUTED', 'Partition Fully Executed'),
            ('JOINT_OWNERSHIP_AMICABLY_RESOLVED', 'Joint Ownership Amicably Resolved'),
            ('SUCCESSION_FULLY_PROCESSED', 'Succession Fully Processed'),
            ('GIFT_FULLY_ACCEPTED', 'Gift Fully Accepted'),
            ('MORTGAGE_FULLY_RELEASED', 'Mortgage Fully Released'),
            ('LEASE_FULLY_TERMINATED', 'Lease Fully Terminated'),
            ('TAX_FULLY_PAID', 'Tax Fully Paid'),
            ('OWNERSHIP_FULLY_TRANSFERRED', 'Ownership Fully Transferred'),
            ('BOUNDARY_FULLY_SURVEYED', 'Boundary Fully Surveyed'),
            ('TITLE_FULLY_CLARIFIED', 'Title Fully Clarified'),
            ('ENCUMBRANCE_FULLY_RESOLVED', 'Encumbrance Fully Resolved'),
            ('INHERITANCE_FULLY_SETTLED', 'Inheritance Fully Settled'),
            ('COURT_ORDER_FULLY_ENFORCED', 'Court Order Fully Enforced'),
            ('GOVERNMENT_ACQUISITION_FULLY_COMPENSATED', 'Government Acquisition Fully Compensated'),
            ('PARTITION_FULLY_IMPLEMENTED', 'Partition Fully Implemented'),
            ('JOINT_OWNERSHIP_FULLY_DISSOLVED', 'Joint Ownership Fully Dissolved'),
            ('SUCCESSION_FULLY_CERTIFIED', 'Succession Fully Certified'),
            ('GIFT_FULLY_PROCESSED', 'Gift Fully Processed'),
            ('MORTGAGE_FULLY_SETTLED', 'Mortgage Fully Settled'),
            ('LEASE_FULLY_RESOLVED', 'Lease Fully Resolved'),
            ('TAX_FULLY_ASSESSED', 'Tax Fully Assessed'),
            ('OWNERSHIP_FULLY_ESTABLISHED', 'Ownership Fully Established'),
            ('BOUNDARY_FULLY_ESTABLISHED', 'Boundary Fully Established'),
            ('TITLE_FULLY_ESTABLISHED', 'Title Fully Established'),
            ('ENCUMBRANCE_FULLY_DOCUMENTED', 'Encumbrance Fully Documented'),
            ('INHERITANCE_FULLY_DOCUMENTED', 'Inheritance Fully Documented'),
            ('COURT_ORDER_FULLY_DOCUMENTED', 'Court Order Fully Documented'),
            ('GOVERNMENT_ACQUISITION_FULLY_DOCUMENTED', 'Government Acquisition Fully Documented'),
            ('PARTITION_FULLY_DOCUMENTED', 'Partition Fully Documented'),
            ('JOINT_OWNERSHIP_FULLY_DOCUMENTED', 'Joint Ownership Fully Documented'),
            ('SUCCESSION_FULLY_DOCUMENTED', 'Succession Fully Documented'),
            ('GIFT_FULLY_DOCUMENTED', 'Gift Fully Documented'),
            ('MORTGAGE_FULLY_DOCUMENTED', 'Mortgage Fully Documented'),
            ('LEASE_FULLY_DOCUMENTED', 'Lease Fully Documented'),
            ('TAX_FULLY_DOCUMENTED', 'Tax Fully Documented'),
            ('OWNERSHIP_FULLY_DOCUMENTED', 'Ownership Fully Documented'),
            ('BOUNDARY_FULLY_DOCUMENTED', 'Boundary Fully Documented'),
            ('TITLE_FULLY_DOCUMENTED', 'Title Fully Documented'),
            ('ENCUMBRANCE_FULLY_DOCUMENTED', 'Encumbrance Fully Documented'),
            ('INHERITANCE_FULLY_DOCUMENTED', 'Inheritance Fully Documented'),
            ('COURT_ORDER_FULLY_DOCUMENTED', 'Court Order Fully Documented'),
            ('GOVERNMENT_ACQUISITION_FULLY_DOCUMENTED', 'Government Acquisition Fully Documented'),
            ('PARTITION_FULLY_DOCUMENTED', 'Partition Fully Documented'),
            ('JOINT_OWNERSHIP_FULLY_DOCUMENTED', 'Joint Ownership Fully Documented'),
            ('SUCCESSION_FULLY_DOCUMENTED', 'Succession Fully Documented'),
            ('GIFT_FULLY_DOCUMENTED', 'Gift Fully Documented'),
            ('MORTGAGE_FULLY_DOCUMENTED', 'Mortgage Fully Documented'),
            ('LEASE_FULLY_DOCUMENTED', 'Lease Fully Documented'),
            ('TAX_FULLY_DOCUMENTED', 'Tax Fully Documented'),
        ],
        default='ACTIVE'
    )
    description = models.TextField()
    amount = models.DecimalField(
        max_digits=15, 
        decimal_places=2,
        null=True, 
        blank=True
    )
    
    # Dates
    created_date = models.DateField()
    expiry_date = models.DateField(null=True, blank=True)
    
    # Parties involved
    creditor = models.CharField(max_length=200, null=True, blank=True)
    reference_number = models.CharField(max_length=100, null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_cleared = models.BooleanField(default=False)
    cleared_date = models.DateField(null=True, blank=True)
    
    # Documents
    supporting_document = models.FileField(
        upload_to='encumbrance_documents/',
        null=True,
        blank=True
    )
    
    # Audit
    created_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='created_encumbrances'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'land_encumbrances'
        verbose_name = _('Land Encumbrance')
        verbose_name_plural = _('Land Encumbrances')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['land_parcel', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.encumbrance_type} - {self.land_parcel.ulpid}"


class LandTaxRecord(models.Model):
    """
    Land tax payment records
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    land_parcel = models.ForeignKey(LandParcel, on_delete=models.CASCADE, related_name='tax_records')
    
    # Tax details
    tax_year = models.IntegerField()
    tax_type = models.CharField(
        max_length=20,
        choices=[
            ('LAND_REVENUE', 'Land Revenue'),
            ('PROPERTY_TAX', 'Property Tax'),
            ('WATER_TAX', 'Water Tax'),
            ('OTHER', 'Other'),
        ]
    )
    
    # Amounts
    assessed_amount = models.DecimalField(max_digits=12, decimal_places=2)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2)
    balance_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Payment details
    payment_date = models.DateField()
    payment_mode = models.CharField(
        max_length=20,
        choices=[
            ('CASH', 'Cash'),
            ('CHEQUE', 'Cheque'),
            ('ONLINE', 'Online'),
            ('DD', 'Demand Draft'),
        ]
    )
    receipt_number = models.CharField(max_length=50)
    
    # Status
    is_paid = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    
    # Audit
    recorded_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='recorded_taxes'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'land_tax_records'
        verbose_name = _('Land Tax Record')
        verbose_name_plural = _('Land Tax Records')
        unique_together = ['land_parcel', 'tax_year', 'tax_type']
        ordering = ['-tax_year', '-payment_date']
        indexes = [
            models.Index(fields=['land_parcel', 'tax_year']),
            models.Index(fields=['is_paid']),
        ]
    
    def __str__(self):
        return f"Tax {self.tax_year} - {self.land_parcel.ulpid}"
