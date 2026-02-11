"""
Serializers for Workflow app
"""

from rest_framework import serializers
from decimal import Decimal
from .models import (
    AssistedDigitizationRequest, MutationRequest, BlockingRequest, 
    SaleInheritanceRequest, ConsentResponse
)
from apps.authentication.serializers import UserSerializer
from apps.land_registry.serializers import LandParcelSerializer


class AssistedDigitizationRequestSerializer(serializers.ModelSerializer):
    """Serializer for Assisted Digitization Request"""
    land_parcel_details = LandParcelSerializer(source='land_parcel', read_only=True)
    requested_by_name = serializers.CharField(source='requested_by.get_full_name', read_only=True)
    vro_verified_by_name = serializers.CharField(source='vro_verified_by.get_full_name', read_only=True)
    tahsildar_verified_by_name = serializers.CharField(source='tahsildar_verified_by.get_full_name', read_only=True)
    
    class Meta:
        model = AssistedDigitizationRequest
        fields = [
            'request_number', 'land_parcel', 'requested_by', 'overall_status',
            'vro_verification_status', 'tahsildar_verification_status',
            'final_approval_status', 'created_at'
        ]
        read_only_fields = [
            'request_number', 'requested_by', 'created_at', 'updated_at'
        ]


class MutationRequestSerializer(serializers.ModelSerializer):
    """Serializer for Mutation Request"""
    land_parcel_details = LandParcelSerializer(source='land_parcel', read_only=True)
    initiated_by_name = serializers.CharField(source='initiated_by.get_full_name', read_only=True)
    
    class Meta:
        model = MutationRequest
        fields = [
            'id', 'land_parcel', 'land_parcel_details', 'mutation_reason',
            'status', 'initiated_by', 'initiated_by_name',
            'owner_consent', 'owner_consent_at',
            'nominee_consent', 'nominee_consent_at',
            'ai_risk_score', 'tahsildar_approved',
            'initiated_at'
        ]
        read_only_fields = [
            'id', 'initiated_by', 'initiated_at'
        ]


class BlockingRequestSerializer(serializers.ModelSerializer):
    """Serializer for Blocking Request"""
    land_parcel_details = LandParcelSerializer(source='land_parcel', read_only=True)
    initiated_by_name = serializers.CharField(source='initiated_by.get_full_name', read_only=True)
    
    class Meta:
        model = BlockingRequest
        fields = [
            'id', 'land_parcel', 'land_parcel_details',
            'blocking_reason', 'written_justification', 'legal_reference_number',
            'court_order', 'dispute_documentation',
            'status', 'initiated_by', 'initiated_by_name',
            'owner_acknowledged', 'owner_acknowledged_at',
            'nominee_acknowledged', 'nominee_acknowledged_at',
            'owner_contested', 'owner_contested_at',
            'nominee_contested', 'nominee_contested_at',
            'rdo_approved', 'rdo_approved_at', 'rdo_remarks',
            'initiated_at'
        ]
        read_only_fields = [
            'id', 'initiated_by', 'initiated_at',
            'owner_acknowledged_at', 'nominee_acknowledged_at',
            'owner_contested_at', 'nominee_contested_at',
            'rdo_approved_at', 'created_at', 'updated_at'
        ]


class SaleInheritanceRequestSerializer(serializers.ModelSerializer):
    """Serializer for Sale/Inheritance Request"""
    land_parcel_details = LandParcelSerializer(source='land_parcel', read_only=True)
    initiated_by_name = serializers.CharField(source='initiated_by.get_full_name', read_only=True)
    
    class Meta:
        model = SaleInheritanceRequest
        fields = [
            'id', 'land_parcel', 'land_parcel_details',
            'transaction_type', 'buyer_name', 'buyer_mobile',
            'heir_name', 'heir_relation', 'transaction_amount',
            'deed_document', 'supporting_documents',
            'status', 'initiated_by', 'initiated_by_name',
            'owner_consent', 'owner_consent_at',
            'nominee_consent', 'nominee_consent_at',
            'documents_verified', 'documents_verified_at',
            'tahsildar_approved', 'tahsildar_approved_at',
            'initiated_at'
        ]
        read_only_fields = [
            'id', 'initiated_by', 'initiated_at',
            'owner_consent_at', 'nominee_consent_at',
            'documents_verified_at', 'tahsildar_approved_at',
            'created_at', 'updated_at'
        ]


class ConsentResponseSerializer(serializers.ModelSerializer):
    """Serializer for Consent Response"""
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    
    class Meta:
        model = ConsentResponse
        fields = [
            'id', 'user', 'user_name', 'request_type', 'request_id',
            'response_type', 'response_message', 'responded_at',
            'ip_address', 'user_agent', 'otp_verified', 'otp_verified_at'
        ]
        read_only_fields = [
            'id', 'user', 'responded_at', 'ip_address', 'user_agent',
            'otp_verified', 'otp_verified_at'
        ]
