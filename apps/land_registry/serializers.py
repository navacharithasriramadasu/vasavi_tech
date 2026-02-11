"""
Serializers for Land Registry app
"""

from rest_framework import serializers
from decimal import Decimal
# Temporarily comment out GIS imports for Windows compatibility
# from django.contrib.gis.geos import Point
from .models import (
    LandParcel, LandOwnershipHistory, LandTaxRecord, SurveyNumber
)
from apps.authentication.serializers import UserSerializer


class SurveyNumberSerializer(serializers.ModelSerializer):
    """Serializer for Survey Number model"""
    village_name = serializers.CharField(source='village.name', read_only=True)
    taluk_name = serializers.CharField(source='village.taluk.name', read_only=True)
    district_name = serializers.CharField(source='village.taluk.revenue_division.district.name', read_only=True)
    state_name = serializers.CharField(source='village.taluk.revenue_division.district.state.name', read_only=True)
    
    class Meta:
        model = SurveyNumber
        fields = [
            'id', 'survey_number', 'subdivision', 'total_area',
            'land_classification', 'soil_type', 'irrigation_source',
            'village_name', 'taluk_name', 'district_name', 'state_name'
        ]


class LandParcelSerializer(serializers.ModelSerializer):
    """Basic serializer for Land Parcel"""
    owner_name = serializers.CharField(source='current_owner.get_full_name', read_only=True)
    owner_mobile = serializers.CharField(source='current_owner.mobile_number', read_only=True)
    survey_number_display = serializers.CharField(source='survey_number.survey_number', read_only=True)
    village_name = serializers.CharField(source='survey_number.village.name', read_only=True)
    taluk_name = serializers.CharField(source='survey_number.village.taluk.name', read_only=True)
    district_name = serializers.CharField(source='survey_number.village.taluk.revenue_division.district.name', read_only=True)
    land_classification = serializers.CharField(source='survey_number.land_classification', read_only=True)
    
    class Meta:
        model = LandParcel
        fields = [
            'id', 'ulpid', 'survey_number', 'survey_number_display',
            'parcel_number', 'area', 'current_owner', 'owner_name',
            'owner_mobile', 'ownership_type', 'ownership_percentage',
            'village_name', 'taluk_name', 'district_name',
            'land_classification', 'is_active', 'is_blocked',
            'is_disputed', 'is_digitized', 'is_verified',
            'verification_level', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'ulpid', 'created_at', 'updated_at', 'is_verified'
        ]


class LandParcelDetailSerializer(LandParcelSerializer):
    """Detailed serializer for Land Parcel with financial data"""
    market_value = serializers.SerializerMethodField()
    guideline_value = serializers.SerializerMethodField()
    documents_count = serializers.SerializerMethodField()
    active_encumbrances_count = serializers.SerializerMethodField()
    ownership_history_count = serializers.SerializerMethodField()
    active_nominees = serializers.SerializerMethodField()
    
    # Geospatial data
    centroid_lat = serializers.SerializerMethodField()
    centroid_lng = serializers.SerializerMethodField()
    
    # Extended location information
    full_location = serializers.SerializerMethodField()
    
    class Meta(LandParcelSerializer.Meta):
        fields = LandParcelSerializer.Meta.fields + [
            'market_value', 'guideline_value', 'documents_count',
            'active_encumbrances_count', 'ownership_history_count',
            'active_nominees', 'centroid_lat', 'centroid_lng',
            'full_location', 'extent_north', 'extent_south',
            'extent_east', 'extent_west', 'is_under_litigation',
            'last_mutation_date'
        ]
    
    def get_market_value(self, obj):
        """Get decrypted market value"""
        try:
            value = obj.get_market_value()
            return float(value) if value else None
        except:
            return None
    
    def get_guideline_value(self, obj):
        """Get decrypted guideline value"""
        try:
            value = obj.get_guideline_value()
            return float(value) if value else None
        except:
            return None
    
    def get_documents_count(self, obj):
        return obj.documents.count()
    
    def get_active_encumbrances_count(self, obj):
        return obj.encumbrances.filter(is_active=True).count()
    
    def get_ownership_history_count(self, obj):
        return obj.ownership_history.count()
    
    def get_active_nominees(self, obj):
        nominees = obj.get_active_nominees()
        return [
            {
                'name': nominee.nominee.get_full_name(),
                'mobile': nominee.nominee.mobile_number,
                'relationship': nominee.relationship_type,
                'can_consent_mutations': nominee.can_consent_mutations
            }
            for nominee in nominees
        ]
    
    def get_centroid_lat(self, obj):
        if obj.centroid:
            return obj.centroid.y
        return None
    
    def get_centroid_lng(self, obj):
        if obj.centroid:
            return obj.centroid.x
        return None
    
    def get_full_location(self, obj):
        """Get complete location hierarchy"""
        village = obj.survey_number.village
        return {
            'survey_number': obj.survey_number.survey_number,
            'subdivision': obj.survey_number.subdivision,
            'village': village.name,
            'village_code': village.code,
            'taluk': village.taluk.name,
            'taluk_code': village.taluk.code,
            'revenue_division': village.taluk.revenue_division.name,
            'revenue_division_code': village.taluk.revenue_division.code,
            'district': village.taluk.revenue_division.district.name,
            'district_code': village.taluk.revenue_division.district.code,
            'state': village.taluk.revenue_division.district.state.name,
            'state_code': village.taluk.revenue_division.district.state.code,
            'pincode': village.pincode
        }


class LandOwnershipHistorySerializer(serializers.ModelSerializer):
    """Serializer for Land Ownership History"""
    previous_owner_name = serializers.CharField(source='previous_owner.get_full_name', read_only=True)
    new_owner_name = serializers.CharField(source='new_owner.get_full_name', read_only=True)
    initiated_by_name = serializers.CharField(source='initiated_by.get_full_name', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.get_full_name', read_only=True)
    transaction_value = serializers.SerializerMethodField()
    
    class Meta:
        model = LandOwnershipHistory
        fields = [
            'id', 'land_parcel', 'previous_owner', 'previous_owner_name',
            'new_owner', 'new_owner_name', 'transaction_type',
            'transaction_value', 'sale_deed_number', 'registration_date',
            'initiated_by', 'initiated_by_name', 'approved_by',
            'approved_by_name', 'approval_date', 'status',
            'created_at', 'effective_date'
        ]
        read_only_fields = [
            'id', 'created_at', 'approved_by', 'approval_date'
        ]
    
    def get_transaction_value(self, obj):
        """Get decrypted transaction value"""
        try:
            value = obj.get_transaction_value()
            return float(value) if value else None
        except:
            return None


# Temporarily comment out LandDocumentSerializer as LandDocument model doesn't exist
# class LandDocumentSerializer(serializers.ModelSerializer):
#     """Serializer for Land Documents"""
#     uploaded_by_name = serializers.CharField(source='uploaded_by.get_full_name', read_only=True)
#     verified_by_name = serializers.CharField(source='verified_by.get_full_name', read_only=True)
#     file_size = serializers.SerializerMethodField()
#     file_extension = serializers.SerializerMethodField()
#     
#     class Meta:
#         model = LandDocument
#         fields = [
#             'id', 'land_parcel', 'document_type', 'document_number',
#             'document_date', 'issued_by', 'document_file',
#             'scanned_copy', 'is_verified', 'verified_by',
#             'verified_by_name', 'verification_date', 'verification_notes',
#             'ai_confidence_score', 'is_fake_suspected',
#             'ai_analysis_details', 'uploaded_by', 'uploaded_by_name',
#             'uploaded_at', 'file_size', 'file_extension'
#         ]
#         read_only_fields = [
#             'id', 'is_verified', 'verified_by', 'verification_date',
#             'ai_confidence_score', 'is_fake_suspected',
#             'ai_analysis_details', 'uploaded_by', 'uploaded_at'
#         ]
#     
#     def get_file_size(self, obj):
#         if obj.document_file:
#             return obj.document_file.size
#         return None
#     
#     def get_file_extension(self, obj):
#         if obj.document_file:
#             return obj.document_file.name.split('.')[-1].lower()
#         return None


# Temporarily comment out LandEncumbranceSerializer as LandEncumbrance model doesn't exist
# class LandEncumbranceSerializer(serializers.ModelSerializer):
#     """Serializer for Land Encumbrances"""
#     created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
#     
#     class Meta:
#         model = LandEncumbrance
#         fields = [
#             'id', 'land_parcel', 'encumbrance_type', 'description',
#             'amount', 'created_date', 'expiry_date', 'creditor',
#             'reference_number', 'is_active', 'is_cleared',
#             'cleared_date', 'supporting_document',
#             'created_by', 'created_by_name', 'created_at'
#         ]
#         read_only_fields = [
#             'id', 'is_cleared', 'cleared_date', 'created_by', 'created_at'
#         ]


class LandTaxRecordSerializer(serializers.ModelSerializer):
    """Serializer for Land Tax Records"""
    recorded_by_name = serializers.CharField(source='recorded_by.get_full_name', read_only=True)
    
    class Meta:
        model = LandTaxRecord
        fields = [
            'id', 'land_parcel', 'tax_year', 'tax_type',
            'assessed_amount', 'paid_amount', 'balance_amount',
            'payment_date', 'payment_mode', 'receipt_number',
            'is_paid', 'is_verified', 'recorded_by',
            'recorded_by_name', 'created_at'
        ]
        read_only_fields = [
            'id', 'balance_amount', 'is_verified', 'recorded_by', 'created_at'
        ]
    
    def validate(self, attrs):
        """Validate tax record data"""
        paid_amount = attrs.get('paid_amount', 0)
        assessed_amount = attrs.get('assessed_amount', 0)
        
        if paid_amount > assessed_amount:
            raise serializers.ValidationError(
                "Paid amount cannot be greater than assessed amount"
            )
        
        # Calculate balance
        attrs['balance_amount'] = assessed_amount - paid_amount
        
        return attrs


class LandParcelCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new Land Parcels"""
    market_value = serializers.DecimalField(
        max_digits=15, 
        decimal_places=2, 
        required=False,
        write_only=True
    )
    guideline_value = serializers.DecimalField(
        max_digits=15, 
        decimal_places=2, 
        required=False,
        write_only=True
    )
    
    class Meta:
        model = LandParcel
        fields = [
            'ulpid', 'survey_number', 'parcel_number', 'area',
            'current_owner', 'ownership_type', 'ownership_percentage',
            'market_value', 'guideline_value', 'extent_north',
            'extent_south', 'extent_east', 'extent_west'
        ]
    
    def create(self, validated_data):
        """Create land parcel with encrypted financial data"""
        market_value = validated_data.pop('market_value', None)
        guideline_value = validated_data.pop('guideline_value', None)
        
        land_parcel = LandParcel.objects.create(**validated_data)
        
        # Set encrypted financial values
        if market_value is not None:
            land_parcel.set_market_value(market_value)
        if guideline_value is not None:
            land_parcel.set_guideline_value(guideline_value)
        
        land_parcel.save()
        return land_parcel


class LandParcelUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating Land Parcels"""
    market_value = serializers.DecimalField(
        max_digits=15, 
        decimal_places=2, 
        required=False,
        write_only=True
    )
    guideline_value = serializers.DecimalField(
        max_digits=15, 
        decimal_places=2, 
        required=False,
        write_only=True
    )
    
    class Meta:
        model = LandParcel
        fields = [
            'area', 'ownership_type', 'ownership_percentage',
            'market_value', 'guideline_value', 'extent_north',
            'extent_south', 'extent_east', 'extent_west'
        ]
    
    def update(self, instance, validated_data):
        """Update land parcel with encrypted financial data"""
        market_value = validated_data.pop('market_value', None)
        guideline_value = validated_data.pop('guideline_value', None)
        
        # Update basic fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        # Update encrypted financial values
        if market_value is not None:
            instance.set_market_value(market_value)
        if guideline_value is not None:
            instance.set_guideline_value(guideline_value)
        
        instance.save()
        return instance


class JurisdictionStatsSerializer(serializers.Serializer):
    """Serializer for jurisdiction statistics"""
    total_parcels = serializers.IntegerField()
    active_parcels = serializers.IntegerField()
    blocked_parcels = serializers.IntegerField()
    disputed_parcels = serializers.IntegerField()
    verified_parcels = serializers.IntegerField()
    total_area = serializers.DecimalField(max_digits=15, decimal_places=2)
    ownership_types = serializers.DictField()
    land_classifications = serializers.DictField()
    recent_mutations = serializers.IntegerField()
