"""
Comprehensive VRO Views - All Functions with SMS Alerts
"""

import os
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import datetime, timedelta
from .models import (
    DigitizationRequest, MutationRequest, BlockingRequest
)
from apps.land_registry.models import LandParcel
from apps.authentication.models import User
from apps.alerts.services_comprehensive import comprehensive_alert_service

@login_required
def vro_dashboard_comprehensive(request):
    """Comprehensive VRO Dashboard with all functions"""
    
    # Get VRO user
    vro_user = request.user
    if vro_user.user_type != 'VRO':
        return redirect('login')
    
    # Get statistics
    total_parcels = LandParcel.objects.count()
    active_parcels = LandParcel.objects.filter(status='ACTIVE').count()
    pending_mutations = MutationRequest.objects.filter(status='PENDING').count()
    pending_blockings = BlockingRequest.objects.filter(status='BLOCKING_PROPOSED').count()
    
    context = {
        'vro_user': vro_user,
        'total_parcels': total_parcels,
        'active_parcels': active_parcels,
        'pending_mutations': pending_mutations,
        'pending_blockings': pending_blockings,
    }
    
    return render(request, 'vro_interface_comprehensive.html', context)

@login_required
@require_http_methods(["POST"])
@csrf_exempt
def api_digitization_request(request):
    """API for new digitization request with SMS alerts"""
    
    try:
        # Get VRO user
        vro_user = request.user
        if vro_user.user_type != 'VRO':
            return JsonResponse({'success': False, 'error': 'Unauthorized'})
        
        # Parse form data
        survey_number = request.POST.get('survey_number')
        village = request.POST.get('village')
        mandal = request.POST.get('mandal')
        district = request.POST.get('district')
        owner_name = request.POST.get('owner_name')
        owner_mobile = request.POST.get('owner_mobile', '8341590704')
        nominee_mobile = request.POST.get('nominee_mobile', '7093211385')
        
        # Handle document upload
        document_file = request.FILES.get('document')
        
        # Generate ULPID
        ulpid = f"TS-{timezone.now().year}-{mandal[:3].upper()}-{village[:3].upper()}-{survey_number.zfill(3)}-001"
        
        # Create or get owner
        owner, created = User.objects.get_or_create(
            mobile_number=owner_mobile,
            defaults={
                'first_name': owner_name.split()[0] if owner_name else 'Unknown',
                'last_name': ' '.join(owner_name.split()[1:]) if owner_name and len(owner_name.split()) > 1 else '',
                'user_type': 'OWNER',
                'is_active': True
            }
        )
        
        # Create land parcel
        land_parcel = LandParcel.objects.create(
            ulpid=ulpid,
            survey_number=survey_number,
            village=village,
            mandal=mandal,
            district=district,
            current_owner=owner,
            status='INACTIVE',  # Inactive until Tahsildar verification
            area_acres=1.0,  # Default
            created_by=vro_user
        )
        
        # Create digitization request
        digitization_request = DigitizationRequest.objects.create(
            land_parcel=land_parcel,
            initiated_by=vro_user,
            status='PENDING_VERIFICATION',
            document=document_file
        )
        
        # Send SMS alerts
        alert_result = comprehensive_alert_service.send_digitization_alert(
            land_parcel, 
            vro_user.get_full_name(), 
            vro_user.mobile_number
        )
        
        # Send alert to Tahsildar
        tahsildar_mobile = "9876543212"  # Default Tahsildar
        tahsildar_message = f"""New digitization request for verification
ULPID: {ulpid}
VRO: {vro_user.get_full_name()}
Please review and approve.
- ILRS System"""
        
        from ...alerts.utils import send_sms
        send_sms(tahsildar_mobile, tahsildar_message)
        
        return JsonResponse({
            'success': True,
            'message': 'Digitization request created successfully',
            'ulpid': ulpid,
            'request_id': digitization_request.id,
            'alerts_sent': alert_result
        })
        
    except Exception as e:
        print(f"Digitization request error: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@login_required
@require_http_methods(["POST"])
@csrf_exempt
def api_mutation_request(request):
    """API for new mutation request with mandatory SMS alerts"""
    
    try:
        # Get VRO user
        vro_user = request.user
        if vro_user.user_type != 'VRO':
            return JsonResponse({'success': False, 'error': 'Unauthorized'})
        
        # Parse form data
        ulpid = request.POST.get('ulpid')
        mutation_reason = request.POST.get('mutation_reason')
        
        # Get land parcel
        land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
        
        # Handle document upload
        document_file = request.FILES.get('document')
        
        # Create mutation request
        mutation_request = MutationRequest.objects.create(
            land_parcel=land_parcel,
            initiated_by=vro_user,
            mutation_reason=mutation_reason,
            status='PENDING_CONSENT',
            supporting_document=document_file
        )
        
        # Update land status
        land_parcel.status = 'MUTATION_PENDING'
        land_parcel.save()
        
        # Send IMMEDIATE SMS alerts (MANDATORY)
        alert_result = comprehensive_alert_service.send_mutation_alert(
            land_parcel,
            vro_user.get_full_name(),
            vro_user.mobile_number,
            mutation_reason
        )
        
        # Send alert to Tahsildar
        tahsildar_mobile = "9876543212"
        tahsildar_message = f"""Mutation initiated - requires consent
ULPID: {ulpid}
VRO: {vro_user.get_full_name()}
Reason: {mutation_reason}
- ILRS System"""
        
        from ...alerts.utils import send_sms
        send_sms(tahsildar_mobile, tahsildar_message)
        
        return JsonResponse({
            'success': True,
            'message': 'Mutation request created - consent required',
            'request_id': mutation_request.id,
            'alerts_sent': alert_result,
            'consent_required': True
        })
        
    except Exception as e:
        print(f"Mutation request error: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@login_required
@require_http_methods(["POST"])
@csrf_exempt
def api_blocking_request(request):
    """API for new blocking request with anti-silent-abuse alerts"""
    
    try:
        # Get VRO user
        vro_user = request.user
        if vro_user.user_type != 'VRO':
            return JsonResponse({'success': False, 'error': 'Unauthorized'})
        
        # Parse form data
        ulpid = request.POST.get('ulpid')
        blocking_reason = request.POST.get('blocking_reason')
        justification = request.POST.get('justification')
        legal_reference = request.POST.get('legal_reference', '')
        
        # Get land parcel
        land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
        
        # Handle document upload
        document_file = request.FILES.get('document')
        
        # Create blocking request
        blocking_request = BlockingRequest.objects.create(
            land_parcel=land_parcel,
            initiated_by=vro_user,
            blocking_reason=blocking_reason,
            justification=justification,
            legal_reference=legal_reference,
            status='BLOCKING_PROPOSED',
            supporting_document=document_file
        )
        
        # Send alerts BEFORE blocking (MANDATORY)
        alert_result = comprehensive_alert_service.send_blocking_alert(
            land_parcel,
            vro_user.get_full_name(),
            vro_user.mobile_number,
            blocking_reason,
            legal_reference
        )
        
        # Send alert to Tahsildar
        tahsildar_mobile = "9876543212"
        tahsildar_message = f"""Blocking proposed - requires approval
ULPID: {ulpid}
VRO: {vro_user.get_full_name()}
Reason: {blocking_reason}
- ILRS System"""
        
        from ...alerts.utils import send_sms
        send_sms(tahsildar_mobile, tahsildar_message)
        
        return JsonResponse({
            'success': True,
            'message': 'Blocking request created - approval required',
            'request_id': blocking_request.id,
            'alerts_sent': alert_result,
            'approval_required': True
        })
        
    except Exception as e:
        print(f"Blocking request error: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@login_required
@require_http_methods(["POST"])
@csrf_exempt
def api_sale_request(request):
    """API for sale initiation with consent alerts"""
    
    try:
        # Get VRO user
        vro_user = request.user
        if vro_user.user_type != 'VRO':
            return JsonResponse({'success': False, 'error': 'Unauthorized'})
        
        # Parse form data
        ulpid = request.POST.get('ulpid')
        
        # Get land parcel
        land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
        
        # Handle document upload
        document_file = request.FILES.get('document')
        
        # Create sale request
        sale_request = SaleRequest.objects.create(
            land_parcel=land_parcel,
            initiated_by=vro_user,
            status='PENDING_CONSENT',
            sale_document=document_file
        )
        
        # Send consent alerts
        alert_result = comprehensive_alert_service.send_sale_alert(
            land_parcel,
            vro_user.get_full_name(),
            vro_user.mobile_number
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Sale request created - consent required',
            'request_id': sale_request.id,
            'alerts_sent': alert_result
        })
        
    except Exception as e:
        print(f"Sale request error: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@login_required
@require_http_methods(["POST"])
@csrf_exempt
def api_inheritance_request(request):
    """API for inheritance initiation with consent alerts"""
    
    try:
        # Get VRO user
        vro_user = request.user
        if vro_user.user_type != 'VRO':
            return JsonResponse({'success': False, 'error': 'Unauthorized'})
        
        # Parse form data
        ulpid = request.POST.get('ulpid')
        
        # Get land parcel
        land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
        
        # Handle document upload
        document_file = request.FILES.get('document')
        
        # Create inheritance request
        inheritance_request = InheritanceRequest.objects.create(
            land_parcel=land_parcel,
            initiated_by=vro_user,
            status='PENDING_CONSENT',
            inheritance_document=document_file
        )
        
        # Send consent alerts
        alert_result = comprehensive_alert_service.send_inheritance_alert(
            land_parcel,
            vro_user.get_full_name(),
            vro_user.mobile_number
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Inheritance request created - consent required',
            'request_id': inheritance_request.id,
            'alerts_sent': alert_result
        })
        
    except Exception as e:
        print(f"Inheritance request error: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@login_required
@require_http_methods(["POST"])
@csrf_exempt
def api_document_upload(request):
    """API for document upload with alerts"""
    
    try:
        # Get VRO user
        vro_user = request.user
        if vro_user.user_type != 'VRO':
            return JsonResponse({'success': False, 'error': 'Unauthorized'})
        
        # Parse form data
        ulpid = request.POST.get('ulpid')
        document_type = request.POST.get('document_type')
        
        # Get land parcel
        land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
        
        # Handle document upload
        document_file = request.FILES.get('document')
        
        # Create document record
        document = LandDocument.objects.create(
            land_parcel=land_parcel,
            document_type=document_type,
            uploaded_by=vro_user,
            file=document_file
        )
        
        # Send alerts
        alert_result = comprehensive_alert_service.send_document_upload_alert(
            land_parcel,
            vro_user.get_full_name(),
            vro_user.mobile_number,
            document_type
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Document uploaded successfully',
            'document_id': document.id,
            'alerts_sent': alert_result
        })
        
    except Exception as e:
        print(f"Document upload error: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@login_required
@require_http_methods(["GET"])
def api_land_details(request, ulpid):
    """API to view land details with mandatory access alerts"""
    
    try:
        # Get VRO user
        vro_user = request.user
        if vro_user.user_type != 'VRO':
            return JsonResponse({'success': False, 'error': 'Unauthorized'})
        
        # Get land parcel
        land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
        
        # Send MANDATORY access alerts
        alert_result = comprehensive_alert_service.send_record_access_alert(
            land_parcel,
            vro_user.get_full_name(),
            vro_user.mobile_number
        )
        
        # Prepare land details
        details = {
            'ulpid': land_parcel.ulpid,
            'survey_number': land_parcel.survey_number,
            'village': land_parcel.village,
            'mandal': land_parcel.mandal,
            'district': land_parcel.district,
            'area_acres': land_parcel.area_acres,
            'status': land_parcel.status,
            'owner': {
                'name': land_parcel.current_owner.get_full_name(),
                'mobile': land_parcel.current_owner.mobile_number
            },
            'created_date': land_parcel.created_date.strftime('%Y-%m-%d'),
            'alerts_sent': alert_result
        }
        
        return JsonResponse({
            'success': True,
            'land_details': details
        })
        
    except Exception as e:
        print(f"Land details error: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@login_required
@require_http_methods(["POST"])
@csrf_exempt
def api_ai_risk_analysis(request):
    """API for AI risk analysis with alerts"""
    
    try:
        # Get VRO user
        vro_user = request.user
        if vro_user.user_type != 'VRO':
            return JsonResponse({'success': False, 'error': 'Unauthorized'})
        
        # Parse form data
        ulpid = request.POST.get('ulpid')
        
        # Get land parcel
        land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
        
        # Simulate AI risk analysis
        import random
        risk_score = round(random.uniform(1.0, 10.0), 1)
        
        risk_reasons = [
            "Repeated mutations by same officer",
            "Multiple document uploads in short time",
            "High-value transaction detected",
            "Unusual access pattern",
            "Potential ownership dispute"
        ]
        
        risk_reason = random.choice(risk_reasons)
        
        # Send alerts
        alert_result = comprehensive_alert_service.send_ai_risk_alert(
            land_parcel,
            risk_score,
            risk_reason
        )
        
        return JsonResponse({
            'success': True,
            'risk_score': risk_score,
            'risk_reason': risk_reason,
            'alerts_sent': alert_result
        })
        
    except Exception as e:
        print(f"AI risk analysis error: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@login_required
@require_http_methods(["GET"])
def api_consent_status(request, ulpid):
    """API to get consent status for a land parcel"""
    
    try:
        # Get VRO user
        vro_user = request.user
        if vro_user.user_type != 'VRO':
            return JsonResponse({'success': False, 'error': 'Unauthorized'})
        
        # Get land parcel
        land_parcel = get_object_or_404(LandParcel, ulpid=ulpid)
        
        # Get latest mutation request
        mutation_request = MutationRequest.objects.filter(
            land_parcel=land_parcel
        ).order_by('-created_date').first()
        
        if mutation_request:
            consent_status = {
                'mutation_id': mutation_request.id,
                'owner_consent': mutation_request.owner_consent,
                'nominee_consent': mutation_request.nominee_consent,
                'status': mutation_request.status,
                'created_date': mutation_request.created_date.strftime('%Y-%m-%d %H:%M:%S')
            }
        else:
            consent_status = {
                'mutation_id': None,
                'owner_consent': 'PENDING',
                'nominee_consent': 'PENDING',
                'status': 'NO_MUTATION',
                'created_date': None
            }
        
        return JsonResponse({
            'success': True,
            'consent_status': consent_status
        })
        
    except Exception as e:
        print(f"Consent status error: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@login_required
@require_http_methods(["POST"])
@csrf_exempt
def api_otp_verification(request):
    """API for OTP verification during registration"""
    
    try:
        # Parse form data
        mobile_number = request.POST.get('mobile_number')
        otp = request.POST.get('otp')
        user_type = request.POST.get('user_type', 'OWNER')
        
        # Generate OTP (for demo, use fixed OTP)
        demo_otp = "123456"
        
        # Send OTP SMS
        alert_result = comprehensive_alert_service.send_otp_registration(
            mobile_number,
            demo_otp,
            user_type
        )
        
        return JsonResponse({
            'success': True,
            'message': 'OTP sent successfully',
            'otp': demo_otp,  # For demo only
            'alerts_sent': alert_result
        })
        
    except Exception as e:
        print(f"OTP verification error: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        })
