"""
Utility functions for Land Registry app
"""

import uuid
import json
from decimal import Decimal
from django.conf import settings
# Temporarily comment out GIS imports for Windows compatibility
# from django.contrib.gis.geos import Point, Polygon
# from django.contrib.gis.measure import Distance
from django.db import transaction
from .models import LandParcel, SurveyNumber


def generate_ulpid(survey_number, parcel_number):
    """
    Generate Unique Land Parcel ID (ULPID)
    Format: STATE-DIST-RD-TALUK-VILL-SURVEY-PARCEL-SEQ
    """
    village = survey_number.village
    taluk = village.taluk
    revenue_division = taluk.revenue_division
    district = revenue_division.district
    state = district.state
    
    # Generate sequence number
    sequence = str(uuid.uuid4().int)[:8].upper()
    
    return f"{state.code}-{district.code}-{revenue_division.code}-{taluk.code}-{village.code}-{survey_number.survey_number}-{parcel_number}-{sequence}"


def calculate_land_value(land_parcel):
    """
    Calculate land value based on various factors
    """
    base_rate = get_base_land_rate(land_parcel.survey_number.village)
    
    # Apply land classification multiplier
    classification_multipliers = {
        'AGRICULTURAL': 1.0,
        'RESIDENTIAL': 3.5,
        'COMMERCIAL': 5.0,
        'INDUSTRIAL': 2.5,
        'GOVERNMENT': 0.5,
        'WASTE': 0.1,
        'FOREST': 0.2,
        'WATER_BODY': 0.1,
    }
    
    multiplier = classification_multipliers.get(
        land_parcel.survey_number.land_classification, 1.0
    )
    
    # Apply location-based adjustments
    location_factor = get_location_factor(land_parcel.survey_number.village)
    
    # Calculate base value
    base_value = Decimal(str(base_rate)) * land_parcel.area * Decimal(str(multiplier)) * Decimal(str(location_factor))
    
    # Apply road access premium
    road_premium = calculate_road_premium(land_parcel)
    
    # Apply irrigation premium for agricultural land
    irrigation_premium = calculate_irrigation_premium(land_parcel)
    
    total_value = base_value + road_premium + irrigation_premium
    
    return total_value.quantize(Decimal('0.01'))


def get_base_land_rate(village):
    """
    Get base land rate for a village (per square meter)
    In production, this would come from government rate tables
    """
    # Mock rates based on village development level
    village_code = village.code
    
    # Higher rates for developed villages
    if village_code.startswith('1'):  # Highly developed
        return Decimal('5000.00')
    elif village_code.startswith('2'):  # Moderately developed
        return Decimal('3000.00')
    elif village_code.startswith('3'):  # Semi-developed
        return Decimal('1500.00')
    else:  # Rural
        return Decimal('500.00')


def get_location_factor(village):
    """
    Get location-based adjustment factor
    """
    # Distance from urban center affects rates
    # In production, this would use GIS data
    village_code = village.code
    
    if village_code.endswith('01'):  # Near urban center
        return Decimal('1.5')
    elif village_code.endswith('02'):  # Suburban
        return Decimal('1.2')
    else:  # Rural
        return Decimal('1.0')


def calculate_road_premium(land_parcel):
    """
    Calculate premium based on road access
    """
    # In production, this would use GIS analysis of road proximity
    # Mock calculation based on parcel number
    parcel_num = int(land_parcel.parcel_number or '0')
    
    if parcel_num % 10 == 0:  # Main road frontage
        return Decimal('100000.00')
    elif parcel_num % 5 == 0:  # Secondary road
        return Decimal('50000.00')
    else:  # Internal road
        return Decimal('10000.00')


def calculate_irrigation_premium(land_parcel):
    """
    Calculate premium for irrigation facilities
    """
    if land_parcel.survey_number.land_classification != 'AGRICULTURAL':
        return Decimal('0.00')
    
    irrigation_source = land_parcel.survey_number.irrigation_source
    
    irrigation_premiums = {
        'CANAL': Decimal('75000.00'),
        'TUBE_WELL': Decimal('50000.00'),
        'OPEN_WELL': Decimal('25000.00'),
        'TANK': Decimal('30000.00'),
        'RAIN_FED': Decimal('0.00'),
    }
    
    return irrigation_premiums.get(irrigation_source, Decimal('0.00'))


def validate_land_parcel_geometry(geometry):
    """
    Validate land parcel geometry
    """
    if not geometry:
        return False, "Geometry is required"
    
    if not isinstance(geometry, Polygon):
        return False, "Geometry must be a polygon"
    
    # Check if polygon is valid
    if not geometry.valid:
        return False, "Invalid polygon geometry"
    
    # Check area (minimum 10 square meters)
    if geometry.area < 10:
        return False, "Land area too small (minimum 10 sq meters)"
    
    # Check if polygon is self-intersecting
    if geometry.intersects(geometry):
        return False, "Self-intersecting polygon"
    
    return True, "Valid geometry"


def calculate_parcel_centroid(geometry):
    """
    Calculate centroid of land parcel
    """
    if geometry and isinstance(geometry, Polygon):
        return geometry.centroid
    return None


def validate_survey_number_uniqueness(survey_number, village, subdivision=None):
    """
    Validate survey number uniqueness within a village
    """
    queryset = SurveyNumber.objects.filter(
        village=village,
        survey_number=survey_number
    )
    
    if subdivision:
        queryset = queryset.filter(subdivision=subdivision)
    else:
        queryset = queryset.filter(subdivision__isnull=True)
    
    return not queryset.exists()


def get_land_parcels_by_owner(owner, include_inactive=False):
    """
    Get all land parcels for a specific owner
    """
    queryset = LandParcel.objects.filter(current_owner=owner)
    
    if not include_inactive:
        queryset = queryset.filter(is_active=True)
    
    return queryset.select_related(
        'survey_number__village__taluk__revenue_division__district__state'
    )


def get_land_parcels_by_jurisdiction(user, include_inactive=False):
    """
    Get land parcels by user jurisdiction
    """
    queryset = LandParcel.objects.all()
    
    if not include_inactive:
        queryset = queryset.filter(is_active=True)
    
    # Apply jurisdiction filter
    jurisdiction_filter = user.get_jurisdiction_filter()
    if jurisdiction_filter:
        if 'village_code' in jurisdiction_filter:
            queryset = queryset.filter(
                survey_number__village__code=jurisdiction_filter['village_code']
            )
        elif 'taluk_code' in jurisdiction_filter:
            queryset = queryset.filter(
                survey_number__village__taluk__code=jurisdiction_filter['taluk_code']
            )
        elif 'revenue_division_code' in jurisdiction_filter:
            queryset = queryset.filter(
                survey_number__village__taluk__revenue_division__code=jurisdiction_filter['revenue_division_code']
            )
        elif 'district_code' in jurisdiction_filter:
            queryset = queryset.filter(
                search_number__village__taluk__revenue_division__district__code=jurisdiction_filter['district_code']
            )
    
    return queryset.select_related(
        'current_owner', 'survey_number__village__taluk__revenue_division__district__state'
    )


def check_land_parcel_conflicts(new_geometry, exclude_parcel=None):
    """
    Check for geometry conflicts with existing land parcels
    """
    conflicts = LandParcel.objects.filter(
        geometry__intersects=new_geometry
    )
    
    if exclude_parcel:
        conflicts = conflicts.exclude(id=exclude_parcel.id)
    
    return conflicts.exists()


def get_jurisdiction_statistics(user):
    """
    Get statistics for user's jurisdiction
    """
    queryset = get_land_parcels_by_jurisdiction(user)
    
    stats = {
        'total_parcels': queryset.count(),
        'active_parcels': queryset.filter(is_active=True).count(),
        'blocked_parcels': queryset.filter(is_blocked=True).count(),
        'disputed_parcels': queryset.filter(is_disputed=True).count(),
        'verified_parcels': queryset.filter(is_verified=True).count(),
        'total_area': queryset.aggregate(
            total_area=models.Sum('area')
        )['total_area'] or Decimal('0.00'),
    }
    
    # Ownership type breakdown
    ownership_types = queryset.values('ownership_type').annotate(
        count=models.Count('id')
    ).order_by('ownership_type')
    stats['ownership_types'] = {
        item['ownership_type']: item['count'] 
        for item in ownership_types
    }
    
    # Land classification breakdown
    land_classifications = queryset.values(
        'survey_number__land_classification'
    ).annotate(
        count=models.Count('id')
    ).order_by('survey_number__land_classification')
    stats['land_classifications'] = {
        item['survey_number__land_classification']: item['count']
        for item in land_classifications
    }
    
    # Recent mutations (last 30 days)
    from datetime import timedelta
    thirty_days_ago = timezone.now() - timedelta(days=30)
    stats['recent_mutations'] = queryset.filter(
        last_mutation_date__gte=thirty_days_ago
    ).count()
    
    return stats


def export_land_parcels_to_geojson(queryset):
    """
    Export land parcels to GeoJSON format
    """
    from django.contrib.gis.serializers.geojson import Serializer
    
    serializer = Serializer()
    geojson_data = serializer.serialize(
        queryset,
        fields=[
            'ulpid', 'area', 'ownership_type', 'is_active',
            'is_blocked', 'is_verified', 'verification_level'
        ],
        geometry_field='geometry',
        use_natural_keys=True
    )
    
    return json.loads(geojson_data)


def import_land_parcels_from_geojson(geojson_data, created_by):
    """
    Import land parcels from GeoJSON data
    """
    from django.contrib.gis.geos import GEOSGeometry
    
    features = geojson_data.get('features', [])
    imported_parcels = []
    errors = []
    
    with transaction.atomic():
        for i, feature in enumerate(features):
            try:
                properties = feature.get('properties', {})
                geometry_data = feature.get('geometry')
                
                if not geometry_data:
                    errors.append(f"Feature {i}: Missing geometry")
                    continue
                
                # Parse geometry
                geometry = GEOSGeometry(str(geometry_data))
                if not isinstance(geometry, Polygon):
                    errors.append(f"Feature {i}: Invalid polygon geometry")
                    continue
                
                # Validate geometry
                is_valid, message = validate_land_parcel_geometry(geometry)
                if not is_valid:
                    errors.append(f"Feature {i}: {message}")
                    continue
                
                # Extract properties
                survey_number_id = properties.get('survey_number')
                parcel_number = properties.get('parcel_number')
                area = properties.get('area', geometry.area)
                ownership_type = properties.get('ownership_type', 'INDIVIDUAL')
                
                if not survey_number_id or not parcel_number:
                    errors.append(f"Feature {i}: Missing survey_number or parcel_number")
                    continue
                
                # Get survey number
                try:
                    survey_number = SurveyNumber.objects.get(id=survey_number_id)
                except SurveyNumber.DoesNotExist:
                    errors.append(f"Feature {i}: Invalid survey_number")
                    continue
                
                # Check for conflicts
                if check_land_parcel_conflicts(geometry):
                    errors.append(f"Feature {i}: Geometry conflicts with existing parcel")
                    continue
                
                # Create land parcel
                land_parcel = LandParcel.objects.create(
                    survey_number=survey_number,
                    parcel_number=parcel_number,
                    area=Decimal(str(area)),
                    geometry=geometry,
                    centroid=calculate_parcel_centroid(geometry),
                    ownership_type=ownership_type,
                    current_owner=created_by,  # Will be updated later
                    created_by=created_by
                )
                
                imported_parcels.append(land_parcel)
                
            except Exception as e:
                errors.append(f"Feature {i}: {str(e)}")
                continue
    
    return {
        'imported_count': len(imported_parcels),
        'imported_parcels': imported_parcels,
        'errors': errors
    }


def calculate_land_tax(land_parcel, tax_year):
    """
    Calculate land tax for a given year
    """
    # Base tax rate per square meter
    base_rate = Decimal('2.50')  # ₹2.50 per square meter per year
    
    # Land classification multipliers
    classification_rates = {
        'AGRICULTURAL': Decimal('0.1'),  # 10% of base rate
        'RESIDENTIAL': Decimal('1.0'),   # 100% of base rate
        'COMMERCIAL': Decimal('2.0'),    # 200% of base rate
        'INDUSTRIAL': Decimal('1.5'),    # 150% of base rate
        'GOVERNMENT': Decimal('0.0'),    # Exempt
        'WASTE': Decimal('0.05'),         # 5% of base rate
        'FOREST': Decimal('0.0'),         # Exempt
        'WATER_BODY': Decimal('0.0'),     # Exempt
    }
    
    classification = land_parcel.survey_number.land_classification
    rate_multiplier = classification_rates.get(classification, Decimal('1.0'))
    
    # Calculate tax
    tax_amount = base_rate * land_parcel.area * rate_multiplier
    
    # Apply concessions for small farmers
    if classification == 'AGRICULTURAL' and land_parcel.area <= 10000:  # <= 1 hectare
        tax_amount *= Decimal('0.5')  # 50% concession
    
    return tax_amount.quantize(Decimal('0.01'))


def generate_land_certificate(land_parcel, certificate_type='OWNERSHIP'):
    """
    Generate land certificate (mock implementation)
    """
    from datetime import datetime
    
    certificate_data = {
        'certificate_type': certificate_type,
        'ulpid': land_parcel.ulpid,
        'survey_number': land_parcel.survey_number.survey_number,
        'parcel_number': land_parcel.parcel_number,
        'area': str(land_parcel.area),
        'owner_name': land_parcel.current_owner.get_full_name(),
        'owner_mobile': land_parcel.current_owner.mobile_number,
        'village': land_parcel.survey_number.village.name,
        'taluk': land_parcel.survey_number.village.taluk.name,
        'district': land_parcel.survey_number.village.taluk.revenue_division.district.name,
        'state': land_parcel.survey_number.village.taluk.revenue_division.district.state.name,
        'issue_date': datetime.now().strftime('%d-%m-%Y'),
        'verification_status': land_parcel.verification_level,
    }
    
    if certificate_type == 'OWNERSHIP':
        certificate_data.update({
            'ownership_type': land_parcel.ownership_type,
            'ownership_percentage': str(land_parcel.ownership_percentage),
        })
    elif certificate_type == 'ENCUMBRANCE':
        # Add encumbrance details
        encumbrances = land_parcel.encumbrances.filter(is_active=True)
        certificate_data['encumbrances'] = [
            {
                'type': enc.encumbrance_type,
                'description': enc.description,
                'amount': str(enc.amount) if enc.amount else None,
                'creditor': enc.creditor,
            }
            for enc in encumbrances
        ]
    
    return certificate_data
