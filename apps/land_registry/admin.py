"""
Admin configuration for Land Registry app
"""

from django.contrib import admin
# Temporarily comment out GIS admin imports for Windows compatibility
# from django.contrib.gis.admin import OSMGeoAdmin
from django.utils.translation import gettext_lazy as _
from django.db.models import Sum
from .models import (
    State, District, RevenueDivision, Taluk, Village, SurveyNumber,
    LandParcel, LandOwnershipHistory, LandTaxRecord
)


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    """State admin"""
    list_display = ['name', 'code', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'code']
    ordering = ['name']


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    """District admin"""
    list_display = ['name', 'state', 'code']
    list_filter = ['state', 'state__is_active']
    search_fields = ['name', 'code', 'state__name']
    ordering = ['state', 'name']


@admin.register(RevenueDivision)
class RevenueDivisionAdmin(admin.ModelAdmin):
    """Revenue Division admin"""
    list_display = ['name', 'district', 'code']
    list_filter = ['district', 'district__state']
    search_fields = ['name', 'code', 'district__name']
    ordering = ['district', 'name']


@admin.register(Taluk)
class TalukAdmin(admin.ModelAdmin):
    """Taluk admin"""
    list_display = ['name', 'revenue_division', 'code']
    list_filter = ['revenue_division', 'revenue_division__district']
    search_fields = ['name', 'code', 'revenue_division__name']
    ordering = ['revenue_division', 'name']


@admin.register(Village)
class VillageAdmin(admin.ModelAdmin):
    """Village admin"""
    list_display = ['name', 'taluk', 'code', 'pincode']
    list_filter = ['taluk', 'taluk__revenue_division']
    search_fields = ['name', 'code', 'pincode', 'taluk__name']
    ordering = ['taluk', 'name']


@admin.register(SurveyNumber)
class SurveyNumberAdmin(admin.ModelAdmin):
    """Survey Number admin (GIS temporarily disabled)"""
    list_display = [
        'survey_number', 'subdivision', 'village', 'total_area',
        'land_classification', 'soil_type', 'irrigation_source'
    ]
    list_filter = [
        'land_classification', 'soil_type', 'irrigation_source',
        'village__taluk', 'village__taluk__revenue_division'
    ]
    search_fields = [
        'survey_number', 'subdivision', 'village__name',
        'village__taluk__name'
    ]
    ordering = ['village', 'survey_number']
    
    # GIS settings
    default_zoom = 12
    default_lon = 82.0  # Center of Andhra Pradesh
    default_lat = 17.0
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('village', 'survey_number', 'subdivision', 'total_area')
        }),
        (_('Classification'), {
            'fields': ('land_classification', 'soil_type', 'irrigation_source')
        }),
        (_('Geospatial Data'), {
            'fields': ('geometry', 'centroid'),
            'classes': ('collapse',)
        }),
    )


# Temporarily comment out LandDocumentInline as LandDocument model doesn't exist
# class LandDocumentInline(admin.TabularInline):
#     """Inline admin for Land Documents"""
#     model = LandDocument
#     extra = 0
#     readonly_fields = ['uploaded_at', 'ai_confidence_score', 'is_fake_suspected']
#     fields = [
#         'document_type', 'document_number', 'document_date',
#         'document_file', 'is_verified', 'verified_by',
#         'ai_confidence_score', 'is_fake_suspected'
#     ]


# Temporarily comment out LandEncumbranceInline as LandEncumbrance model doesn't exist
# class LandEncumbranceInline(admin.TabularInline):
#     """Inline admin for Land Encumbrances"""
#     model = LandEncumbrance
#     extra = 0
#     readonly_fields = ['created_at']
#     fields = [
#         'encumbrance_type', 'description', 'amount',
#         'created_date', 'expiry_date', 'creditor',
#         'reference_number', 'is_active', 'is_cleared'
#     ]


class LandTaxRecordInline(admin.TabularInline):
    """Inline admin for Land Tax Records"""
    model = LandTaxRecord
    extra = 0
    readonly_fields = ['created_at']
    fields = [
        'tax_year', 'tax_type', 'assessed_amount',
        'paid_amount', 'balance_amount', 'payment_date',
        'payment_mode', 'receipt_number', 'is_paid', 'is_verified'
    ]


@admin.register(LandParcel)
class LandParcelAdmin(admin.ModelAdmin):
    """Land Parcel admin (GIS temporarily disabled)"""
    list_display = [
        'ulpid', 'survey_number', 'parcel_number', 'current_owner',
        'area', 'ownership_type', 'is_active', 'is_blocked',
        'is_verified', 'verification_level', 'created_at'
    ]
    list_filter = [
        'ownership_type', 'is_active', 'is_blocked', 'is_disputed',
        'is_verified', 'verification_level', 'survey_number__land_classification',
        'survey_number__village__taluk', 'created_at'
    ]
    search_fields = [
        'ulpid', 'survey_number__survey_number', 'parcel_number',
        'current_owner__first_name', 'current_owner__last_name',
        'current_owner__mobile_number'
    ]
    ordering = ['-created_at']
    readonly_fields = [
        'ulpid', 'created_at', 'updated_at', 'last_mutation_date'
    ]
    
    # GIS settings
    default_zoom = 15
    default_lon = 82.0
    default_lat = 17.0
    
    inlines = [
        # LandDocumentInline,  # Commented out - LandDocument model doesn't exist
        # LandEncumbranceInline,  # Commented out - LandEncumbrance model doesn't exist
        LandTaxRecordInline
    ]
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': (
                'ulpid', 'survey_number', 'parcel_number', 'area',
                'current_owner', 'ownership_type', 'ownership_percentage'
            )
        }),
        (_('Physical Characteristics'), {
            'fields': (
                'extent_north', 'extent_south', 'extent_east', 'extent_west'
            ),
            'classes': ('collapse',)
        }),
        (_('Geospatial Data'), {
            'fields': ('geometry', 'centroid'),
            'classes': ('collapse',)
        }),
        (_('Status'), {
            'fields': (
                'is_active', 'is_blocked', 'is_disputed', 'is_under_litigation',
                'is_digitized', 'is_verified', 'verification_level'
            )
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at', 'last_mutation_date'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'current_owner', 'survey_number__village__taluk__revenue_division__district__state'
        )
    
    def save_model(self, request, obj, form, change):
        """Auto-generate ULPID and handle financial data encryption"""
        if not change:  # Creating new object
            if not obj.ulpid:
                from .utils import generate_ulpid
                obj.ulpid = generate_ulpid(obj.survey_number, obj.parcel_number)
        
        super().save_model(request, obj, form, change)


@admin.register(LandOwnershipHistory)
class LandOwnershipHistoryAdmin(admin.ModelAdmin):
    """Land Ownership History admin"""
    list_display = [
        'land_parcel', 'transaction_status', 'previous_owner',
        'new_owner', 'created_at'
    ]
    list_filter = [
        'transaction_status', 'created_at',
        'land_parcel__survey_number__village__taluk'
    ]
    search_fields = [
        'land_parcel__ulpid',
        'previous_owner__first_name', 'previous_owner__last_name',
        'new_owner__first_name', 'new_owner__last_name'
    ]
    ordering = ['-created_at']
    readonly_fields = [
        'id', 'created_at'
    ]
    
    fieldsets = (
        (_('Transaction Details'), {
            'fields': (
                'land_parcel', 'transaction_status', 'previous_owner', 'new_owner'
            )
        }),
        (_('Additional Information'), {
            'fields': (
                'description', 'amount'
            ),
            'classes': ('collapse',)
        }),
        (_('Dates'), {
            'fields': (
                'created_date', 'expiry_date'
            )
        }),
        (_('Status'), {
            'fields': (
                'is_active', 'is_cleared', 'cleared_date'
            )
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'land_parcel', 'previous_owner', 'new_owner'
        )


# Temporarily comment out LandDocumentAdmin as LandDocument model doesn't exist
# @admin.register(LandDocument)
class LandDocumentAdmin(admin.ModelAdmin):
    #     """Land Document admin"""
#     list_display = [
#         'land_parcel', 'document_type', 'document_number',
#         'is_verified', 'is_fake_suspected', 'ai_confidence_score',
#         'uploaded_by', 'uploaded_at'
#     ]
#     list_filter = [
#         'document_type', 'is_verified', 'is_fake_suspected',
#         'uploaded_at', 'land_parcel__survey_number__village__taluk'
#     ]
#     search_fields = [
#         'land_parcel__ulpid', 'document_number', 'issued_by',
#         'uploaded_by__first_name', 'uploaded_by__last_name'
#     ]
#     ordering = ['-uploaded_at']
#     readonly_fields = [
#         'uploaded_at', 'ai_confidence_score', 'is_fake_suspected',
#         'ai_analysis_details'
#     ]
#     
#     fieldsets = (
#         (_('Document Details'), {
#             'fields': (
#                 'land_parcel', 'document_type', 'document_number',
#                 'document_date', 'issued_by'
#             )
#         }),
#         (_('Files'), {
#             'fields': ('document_file', 'scanned_copy')
#         }),
#         (_('Verification'), {
#             'fields': (
#                 'is_verified', 'verified_by', 'verification_date',
#                 'verification_notes'
#             )
#         }),
#         (_('AI Analysis'), {
#             'fields': (
#                 'ai_confidence_score', 'is_fake_suspected', 'ai_analysis_details'
#             ),
#             'classes': ('collapse',)
#         }),
#         (_('Audit'), {
#             'fields': ('uploaded_by', 'uploaded_at'),
#             'classes': ('collapse',)
#         }),
#     )
    
#     def get_queryset(self, request):
#         return super().get_queryset(request).select_related(
#             'land_parcel', 'uploaded_by', 'verified_by'
#         )


# Temporarily comment out LandEncumbranceAdmin as LandEncumbrance model doesn't exist
# @admin.register(LandEncumbrance)
# class LandEncumbranceAdmin(admin.ModelAdmin):
#     """Land Encumbrance admin"""
#     list_display = [
#         'land_parcel', 'encumbrance_type', 'amount',
#         'is_active', 'is_cleared', 'created_by', 'created_at'
#     ]
#     list_filter = [
#         'encumbrance_type', 'is_active', 'is_cleared',
#         'created_at', 'land_parcel__survey_number__village__taluk'
#     ]
#     search_fields = [
#         'land_parcel__ulpid', 'description', 'creditor',
#         'reference_number', 'created_by__first_name'
#     ]
#     ordering = ['-created_at']
#     readonly_fields = ['created_at']
#     
#     fieldsets = (
#         (_('Encumbrance Details'), {
#             'fields': (
#                 'land_parcel', 'encumbrance_type', 'description', 'amount'
#             )
#         }),
#         (_('Dates & Parties'), {
#             'fields': (
#                 'created_date', 'expiry_date', 'creditor',
#                 'reference_number', 'created_by'
#             )
#         }),
#         (_('Status'), {
#             'fields': ('is_active', 'is_cleared', 'cleared_date')
#         }),
#         (_('Documents'), {
#             'fields': ('supporting_document',)
#         }),
#         (_('Audit'), {
#             'fields': ('created_by', 'created_at'),
#             'classes': ('collapse',)
#         }),
# #     )
    
#     def get_queryset(self, request):
#         return super().get_queryset(request).select_related(
#             'land_parcel', 'created_by'
#         )


# @admin.register(LandTaxRecord)
# class LandTaxRecordAdmin(admin.ModelAdmin):
    """Land Tax Record admin"""
    list_display = [
        'land_parcel', 'tax_year', 'tax_type',
        'assessed_amount', 'paid_amount', 'balance_amount',
        'is_paid', 'is_verified', 'recorded_by', 'created_at'
    ]
    list_filter = [
        'tax_year', 'tax_type', 'is_paid', 'is_verified',
        'payment_mode', 'created_at',
        'land_parcel__survey_number__village__taluk'
    ]
    search_fields = [
        'land_parcel__ulpid', 'receipt_number',
        'recorded_by__first_name', 'recorded_by__last_name'
    ]
    ordering = ['-tax_year', '-created_at']
    readonly_fields = ['created_at']
    
    fieldsets = (
        (_('Tax Details'), {
            'fields': (
                'land_parcel', 'tax_year', 'tax_type'
            )
        }),
        (_('Amounts'), {
            'fields': (
                'assessed_amount', 'paid_amount', 'balance_amount'
            )
        }),
        (_('Payment Information'), {
            'fields': (
                'payment_date', 'payment_mode', 'receipt_number'
            )
        }),
        (_('Status'), {
            'fields': ('is_paid', 'is_verified')
        }),
        (_('Audit'), {
            'fields': ('recorded_by', 'created_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'land_parcel', 'recorded_by'
        )
    
    def get_readonly_fields(self, request, obj=None):
        """Make balance_amount readonly"""
        readonly = list(self.readonly_fields)
        if obj:  # Editing existing object
            readonly.append('balance_amount')
        return readonly
