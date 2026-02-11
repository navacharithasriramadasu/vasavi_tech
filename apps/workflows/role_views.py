"""
Role-based views for ILRS interfaces
"""

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.http import JsonResponse


def guest_interface(request):
    """Guest/Public interface - informational only"""
    return render(request, 'guest_interface.html')


@login_required
def owner_interface(request):
    """Land Owner interface - awareness + consent"""
    if request.user.user_type != 'LAND_OWNER':
        return redirect('login')
    return render(request, 'owner_interface.html')


@login_required
def nominee_interface(request):
    """Nominee interface - second-level protection"""
    if request.user.user_type != 'NOMINEE':
        return redirect('login')
    return render(request, 'nominee_interface.html')


@login_required
def vro_interface(request):
    """VRO interface - initiation of legal workflows"""
    if request.user.user_type != 'VRO':
        return redirect('login')
    
    # Get statistics for the dashboard
    from apps.land_registry.models import LandParcel
    from apps.workflows.models import MutationRequest, BlockingRequest
    
    total_parcels = LandParcel.objects.count()
    active_parcels = LandParcel.objects.filter(is_active=True).count()
    pending_mutations = MutationRequest.objects.filter(status__in=['PENDING_CONSENT', 'OWNER_APPROVED', 'NOMINEE_APPROVED', 'BOTH_APPROVED', 'AI_PROCESSING', 'TAHSILDAR_REVIEW']).count()
    pending_blockings = BlockingRequest.objects.filter(status__in=['PROPOSED', 'OWNER_ACKNOWLEDGED', 'NOMINEE_ACKNOWLEDGED', 'OWNER_CONTESTED', 'NOMINEE_CONTESTED', 'RDO_REVIEW']).count()
    
    context = {
        'vro_user': request.user,
        'total_parcels': total_parcels,
        'active_parcels': active_parcels,
        'pending_mutations': pending_mutations,
        'pending_blockings': pending_blockings,
    }
    
    return render(request, 'vro_interface.html', context)


@login_required
def tahsildar_interface(request):
    """Tahsildar interface - legal validation & approval"""
    if request.user.user_type != 'TAHSILDAR':
        return redirect('login')
    return render(request, 'tahsildar_interface.html')


@login_required
def rdo_interface(request):
    """RDO interface - dispute resolution & escalation"""
    if request.user.user_type != 'RDO':
        return redirect('login')
    return render(request, 'rdo_interface.html')


@login_required
def vigilance_interface(request):
    """Vigilance interface - anti-corruption oversight"""
    if request.user.user_type != 'VIGILANCE':
        return redirect('login')
    return render(request, 'vigilance_interface.html')


@login_required
def admin_interface(request):
    """Admin interface - system configuration"""
    if not request.user.is_staff:
        return redirect('login')
    return render(request, 'admin_interface.html')


def logout_view(request):
    """Logout view"""
    logout(request)
    return redirect('guest_interface')


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_interface(request):
    """Return appropriate interface based on user type"""
    user_type = request.user.user_type
    
    interface_map = {
        'LAND_OWNER': 'owner_interface.html',
        'NOMINEE': 'nominee_interface.html',
        'VRO': 'vro_interface.html',
        'TAHSILDAR': 'tahsildar_interface.html',
        'RDO': 'rdo_interface.html',
        'VIGILANCE': 'vigilance_interface.html',
    }
    
    if request.user.is_staff:
        template = 'admin_interface.html'
    elif user_type in interface_map:
        template = interface_map[user_type]
    else:
        template = 'guest_interface.html'
    
    return render(request, template)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def owner_land_parcels(request):
    """Get land parcels for current owner"""
    if request.user.user_type != 'LAND_OWNER':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    from apps.land_registry.models import LandParcel
    parcels = LandParcel.objects.filter(current_owner=request.user)
    
    data = []
    for parcel in parcels:
        data.append({
            'ulpid': parcel.ulpid,
            'area': parcel.area_acres,
            'village': parcel.survey_number.village.name,
            'status': parcel.status,
            'survey_number': parcel.survey_number.survey_number,
        })
    
    return JsonResponse({'land_parcels': data})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def pending_consents(request):
    """Get pending consents for current user"""
    if request.user.user_type not in ['LAND_OWNER', 'NOMINEE']:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    # TODO: Implement consent logic
    return JsonResponse({'pending_consents': []})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_consent(request, consent_id):
    """Submit consent for a request"""
    if request.user.user_type not in ['LAND_OWNER', 'NOMINEE']:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    action = request.data.get('action')
    consent_method = request.data.get('consent_method', 'WEB')
    
    if action not in ['approve', 'reject']:
        return JsonResponse({'error': 'Invalid action'}, status=400)
    
    # TODO: Implement consent submission logic
    return JsonResponse({'message': f'Consent {action}ed successfully'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def vro_jurisdiction_lands(request):
    """Get land parcels in VRO jurisdiction"""
    if request.user.user_type != 'VRO':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    from apps.land_registry.models import LandParcel
    
    # Get VRO jurisdiction filter
    jurisdiction_filter = request.user.get_jurisdiction_filter()
    
    parcels = LandParcel.objects.all()
    if jurisdiction_filter and 'village_code' in jurisdiction_filter:
        parcels = parcels.filter(survey_number__village__code=jurisdiction_filter['village_code'])
    
    data = []
    for parcel in parcels:
        data.append({
            'ulpid': parcel.ulpid,
            'area': parcel.area_acres,
            'owner': parcel.current_owner.get_full_name(),
            'village': parcel.survey_number.village.name,
            'status': parcel.status,
        })
    
    return JsonResponse({'land_parcels': data})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def tahsildar_pending_digitization(request):
    """Get pending digitization requests for Tahsildar"""
    if request.user.user_type != 'TAHSILDAR':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    # TODO: Implement digitization pending logic
    return JsonResponse({'pending_requests': []})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def tahsildar_pending_mutations(request):
    """Get pending mutation requests for Tahsildar"""
    if request.user.user_type != 'TAHSILDAR':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    # TODO: Implement mutation pending logic
    return JsonResponse({'pending_requests': []})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def vigilance_statistics(request):
    """Get vigilance statistics"""
    if request.user.user_type != 'VIGILANCE':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    # TODO: Implement statistics logic
    return JsonResponse({
        'total_actions': 1234,
        'high_risk_cases': 8,
        'active_officers': 45,
        'audit_logs_today': 567,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def vigilance_activity_patterns(request):
    """Get officer activity patterns for vigilance"""
    if request.user.user_type != 'VIGILANCE':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    # TODO: Implement activity patterns logic
    return JsonResponse({'activity_patterns': []})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def vigilance_high_risk_cases(request):
    """Get high risk cases for vigilance"""
    if request.user.user_type != 'VIGILANCE':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    # TODO: Implement high risk cases logic
    return JsonResponse({'high_risk_cases': []})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def initiate_digitization(request):
    """VRO initiates land digitization"""
    if request.user.user_type != 'VRO':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    # TODO: Implement digitization initiation
    return JsonResponse({'message': 'Digitization initiated successfully'})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def initiate_mutation(request):
    """VRO initiates mutation request"""
    if request.user.user_type != 'VRO':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    # TODO: Implement mutation initiation
    return JsonResponse({'message': 'Mutation initiated successfully'})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def initiate_blocking(request):
    """VRO/Tahsildar initiates record blocking"""
    if request.user.user_type not in ['VRO', 'TAHSILDAR']:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    # TODO: Implement blocking initiation
    return JsonResponse({'message': 'Blocking initiated successfully'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def system_status_public(request):
    """Public system status"""
    return JsonResponse({
        'status': 'healthy',
        'system': 'ILRS',
        'version': '1.0.0',
        'environment': 'production' if not request.user.is_staff else 'development'
    })
