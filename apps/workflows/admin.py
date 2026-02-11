"""
Admin configuration for Workflows app
"""

from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from apps.land_registry.models import LandParcel, SurveyNumber
from .models import (
    AssistedDigitizationRequest, MutationRequest, 
    BlockingRequest, SaleInheritanceRequest, ConsentResponse
)


@admin.register(AssistedDigitizationRequest)
class AssistedDigitizationRequestAdmin(admin.ModelAdmin):
    """Assisted Digitization Request admin"""
    list_display = [
        'request_number', 'land_parcel', 'requested_by', 'vro_verification_status',
        'tahsildar_verification_status'
    ]
    list_filter = [
        'vro_verification_status', 'tahsildar_verification_status'
    ]
    search_fields = [
        'request_number', 'land_parcel__ulpid',
        'requested_by__first_name', 'requested_by__last_name'
    ]
    ordering = ['-request_number']
    readonly_fields = [
        'request_number', 'requested_by', 'land_parcel'
    ]


@admin.register(MutationRequest)
class MutationRequestAdmin(admin.ModelAdmin):
    """Mutation Request admin"""
    list_display = [
        'id', 'land_parcel', 'mutation_reason', 'status',
        'initiated_by', 'owner_consent', 'nominee_consent',
        'initiated_at'
    ]
    list_filter = [
        'status', 'mutation_reason', 'owner_consent', 'nominee_consent'
    ]
    search_fields = [
        'id', 'land_parcel__ulpid',
        'initiated_by__first_name', 'initiated_by__last_name'
    ]
    ordering = ['-initiated_at']
    readonly_fields = [
        'id', 'initiated_by', 'initiated_at',
        'owner_consent_at', 'nominee_consent_at'
    ]


@admin.register(BlockingRequest)
class BlockingRequestAdmin(admin.ModelAdmin):
    """Record Blocking Request admin"""
    list_display = [
        'id', 'land_parcel', 'blocking_reason', 'status',
        'initiated_by', 'owner_acknowledged', 'nominee_acknowledged',
        'rdo_approved', 'initiated_at'
    ]
    list_filter = [
        'status', 'blocking_reason', 'owner_acknowledged', 
        'nominee_acknowledged', 'rdo_approved'
    ]
    search_fields = [
        'id', 'land_parcel__ulpid',
        'initiated_by__first_name', 'initiated_by__last_name',
        'legal_reference_number'
    ]
    ordering = ['-initiated_at']
    readonly_fields = [
        'id', 'initiated_by', 'initiated_at',
        'owner_acknowledged_at', 'nominee_acknowledged_at',
        'rdo_approved_at'
    ]


@admin.register(SaleInheritanceRequest)
class SaleInheritanceRequestAdmin(admin.ModelAdmin):
    """Sale/Inheritance Request admin"""
    list_display = [
        'id', 'land_parcel', 'transaction_type', 'status',
        'initiated_by', 'owner_consent', 'nominee_consent',
        'tahsildar_approved', 'initiated_at'
    ]
    list_filter = [
        'status', 'transaction_type', 'owner_consent', 
        'nominee_consent', 'tahsildar_approved'
    ]
    search_fields = [
        'id', 'land_parcel__ulpid',
        'initiated_by__first_name', 'initiated_by__last_name',
        'buyer_name', 'heir_name'
    ]
    ordering = ['-initiated_at']
    readonly_fields = [
        'id', 'initiated_by', 'initiated_at',
        'owner_consent_at', 'nominee_consent_at',
        'documents_verified_at', 'tahsildar_approved_at'
    ]


@admin.register(ConsentResponse)
class ConsentResponseAdmin(admin.ModelAdmin):
    """Consent Response admin"""
    list_display = [
        'user', 'request_type', 'request_id', 'response_type',
        'otp_verified', 'responded_at'
    ]
    list_filter = [
        'request_type', 'response_type', 'otp_verified'
    ]
    search_fields = [
        'user__first_name', 'user__last_name', 
        'request_id', 'response_type'
    ]
    ordering = ['-responded_at']
    readonly_fields = [
        'user', 'request_type', 'request_id', 'response_type',
        'responded_at', 'ip_address', 'user_agent',
        'otp_verified', 'otp_verified_at'
    ]
