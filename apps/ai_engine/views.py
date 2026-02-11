"""
AI Engine Views for ILRS
Handles fraud risk assessment, document analysis, and AI predictions
"""

import uuid
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (
    FraudRiskAssessment, DocumentAnalysis, AnomalyDetection,
    PredictionModel, ModelPrediction, LearningFeedback
)
from .serializers import (
    FraudRiskAssessmentSerializer, DocumentAnalysisSerializer,
    AnomalyDetectionSerializer, PredictionModelSerializer,
    ModelPredictionSerializer, LearningFeedbackSerializer
)
from .services import FraudRiskService, DocumentAnalysisService, AnomalyDetectionService
from .tasks import assess_fraud_risk, detect_anomalies


class FraudRiskAssessmentListView(generics.ListAPIView):
    """
    List fraud risk assessments
    """
    serializer_class = FraudRiskAssessmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'assessment_type', 'risk_level', 'ai_recommendation',
        'human_review_required'
    ]
    search_fields = ['related_object_id', 'explanation']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """
        Filter based on user role and jurisdiction
        """
        user = self.request.user
        queryset = FraudRiskAssessment.objects.select_related('reviewed_by')
        
        # Regular users see only assessments related to their data
        if user.user_type in ['LAND_OWNER', 'NOMINEE']:
            # Filter by user's land parcels and transactions
            from apps.land_registry.models import LandParcel
            user_parcels = LandParcel.objects.filter(current_owner=user)
            user_parcels |= LandParcel.objects.filter(
                nominee_relationships__nominee=user,
                nominee_relationships__is_active=True
            )
            
            queryset = queryset.filter(
                models.Q(related_object_type='LandParcel') &
                models.Q(related_object_id__in=[str(p.id) for p in user_parcels])
            )
        
        # Government officials see assessments in their jurisdiction
        elif user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            jurisdiction_filter = user.get_jurisdiction_filter()
            if jurisdiction_filter:
                # Filter by land parcels in jurisdiction
                from apps.land_registry.models import LandParcel
                jurisdiction_parcels = LandParcel.objects.all()
                
                if 'village_code' in jurisdiction_filter:
                    jurisdiction_parcels = jurisdiction_parcels.filter(
                        survey_number__village__code=jurisdiction_filter['village_code']
                    )
                elif 'taluk_code' in jurisdiction_filter:
                    jurisdiction_parcels = jurisdiction_parcels.filter(
                        survey_number__village__taluk__code=jurisdiction_filter['taluk_code']
                    )
                elif 'revenue_division_code' in jurisdiction_filter:
                    jurisdiction_parcels = jurisdiction_parcels.filter(
                        survey_number__village__taluk__revenue_division__code=jurisdiction_filter['revenue_division_code']
                    )
                
                queryset = queryset.filter(
                    related_object_type='LandParcel',
                    related_object_id__in=[str(p.id) for p in jurisdiction_parcels]
                )
        
        # Admin and vigilance see all assessments
        elif user.user_type in ['ADMIN', 'VIGILANCE']:
            pass
        
        return queryset


class FraudRiskAssessmentDetailView(generics.RetrieveAPIView):
    """
    Retrieve fraud risk assessment details
    """
    serializer_class = FraudRiskAssessmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        if user.user_type in ['LAND_OWNER', 'NOMINEE']:
            # Similar filtering as list view
            from apps.land_registry.models import LandParcel
            user_parcels = LandParcel.objects.filter(current_owner=user)
            user_parcels |= LandParcel.objects.filter(
                nominee_relationships__nominee=user,
                nominee_relationships__is_active=True
            )
            
            return FraudRiskAssessment.objects.filter(
                related_object_type='LandParcel',
                related_object_id__in=[str(p.id) for p in user_parcels]
            ).select_related('reviewed_by')
        
        return FraudRiskAssessment.objects.select_related('reviewed_by')


class DocumentAnalysisListView(generics.ListAPIView):
    """
    List document analyses
    """
    serializer_class = DocumentAnalysisSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'document_type', 'is_fake_suspected', 'human_verified',
        'verification_result'
    ]
    search_fields = ['file_hash', 'extracted_text']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """
        Filter based on user role and jurisdiction
        """
        user = self.request.user
        queryset = DocumentAnalysis.objects.select_related('verified_by')
        
        # Apply similar jurisdiction-based filtering as risk assessments
        if user.user_type in ['LAND_OWNER', 'NOMINEE']:
            # Users see only their document analyses
            pass  # Would need to relate documents to users
        
        elif user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            # Filter by jurisdiction
            pass
        
        elif user.user_type in ['ADMIN', 'VIGILANCE']:
            pass
        
        return queryset


class DocumentAnalysisDetailView(generics.RetrieveUpdateAPIView):
    """
    Retrieve and update document analysis
    """
    serializer_class = DocumentAnalysisSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return DocumentAnalysis.objects.select_related('verified_by')
    
    def update(self, request, *args, **kwargs):
        """
        Update document verification
        """
        user = request.user
        document_analysis = self.get_object()
        
        # Only authorized users can verify documents
        if user.user_type not in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']:
            return Response(
                {'error': 'You do not have permission to verify documents'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Update verification fields
        verification_result = request.data.get('verification_result')
        verification_comments = request.data.get('verification_comments')
        
        if verification_result:
            document_analysis.human_verified = True
            document_analysis.verified_by = user
            document_analysis.verification_date = timezone.now()
            document_analysis.verification_result = verification_result
            document_analysis.verification_comments = verification_comments
            document_analysis.save()
            
            return Response({
                'message': 'Document verification updated successfully',
                'verification_result': verification_result
            })
        
        return super().update(request, *args, **kwargs)


class AnomalyDetectionListView(generics.ListAPIView):
    """
    List anomaly detections
    """
    serializer_class = AnomalyDetectionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'anomaly_type', 'severity_level', 'status', 'detection_method'
    ]
    search_fields = ['anomaly_data', 'investigation_result']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """
        Filter based on user role and jurisdiction
        """
        user = self.request.user
        queryset = AnomalyDetection.objects.select_related(
            'related_user', 'related_land_parcel', 'investigated_by'
        )
        
        # Apply jurisdiction-based filtering
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            jurisdiction_filter = user.get_jurisdiction_filter()
            if jurisdiction_filter:
                # Filter by land parcels in jurisdiction
                from apps.land_registry.models import LandParcel
                jurisdiction_parcels = LandParcel.objects.all()
                
                if 'village_code' in jurisdiction_filter:
                    jurisdiction_parcels = jurisdiction_parcels.filter(
                        survey_number__village__code=jurisdiction_filter['village_code']
                    )
                elif 'taluk_code' in jurisdiction_filter:
                    jurisdiction_parcels = jurisdiction_parcels.filter(
                        survey_number__village__taluk__code=jurisdiction_filter['taluk_code']
                    )
                elif 'revenue_division_code' in jurisdiction_filter:
                    jurisdiction_parcels = jurisdiction_parcels.filter(
                        survey_number__village__taluk__revenue_division__code=jurisdiction_filter['revenue_division_code']
                    )
                
                queryset = queryset.filter(
                    related_land_parcel__in=jurisdiction_parcels
                )
        
        # Admin and vigilance see all anomalies
        elif user.user_type in ['ADMIN', 'VIGILANCE']:
            pass
        
        # Regular users see anomalies related to their data
        elif user.user_type in ['LAND_OWNER', 'NOMINEE']:
            queryset = queryset.filter(related_user=user)
        
        return queryset


class AnomalyDetectionDetailView(generics.RetrieveUpdateAPIView):
    """
    Retrieve and update anomaly detection
    """
    serializer_class = AnomalyDetectionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return AnomalyDetection.objects.select_related(
            'related_user', 'related_land_parcel', 'investigated_by'
        )
    
    def update(self, request, *args, **kwargs):
        """
        Update anomaly investigation
        """
        user = request.user
        anomaly = self.get_object()
        
        # Only authorized users can investigate anomalies
        if user.user_type not in ['TAHSILDAR', 'RDO', 'ADMIN', 'VIGILANCE']:
            return Response(
                {'error': 'You do not have permission to investigate anomalies'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Update investigation fields
        investigation_result = request.data.get('investigation_result')
        status = request.data.get('status')
        
        if investigation_result or status:
            anomaly.investigated_by = user
            anomaly.investigation_date = timezone.now()
            
            if investigation_result:
                anomaly.investigation_result = investigation_result
            
            if status:
                anomaly.status = status
                
                if status == 'RESOLVED':
                    anomaly.resolution_date = timezone.now()
                    anomaly.resolution_details = request.data.get('resolution_details', '')
            
            anomaly.save()
            
            return Response({
                'message': 'Anomaly investigation updated successfully',
                'status': anomaly.status
            })
        
        return super().update(request, *args, **kwargs)


class PredictionModelListView(generics.ListAPIView):
    """
    List AI prediction models (admin only)
    """
    serializer_class = PredictionModelSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'model_type', 'is_active', 'is_production'
    ]
    search_fields = ['model_name', 'description']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """
        Only admin and vigilance can view models
        """
        user = self.request.user
        
        if user.user_type in ['ADMIN', 'VIGILANCE']:
            return PredictionModel.objects.all()
        
        return PredictionModel.objects.none()


class ModelPredictionListView(generics.ListAPIView):
    """
    List model predictions
    """
    serializer_class = ModelPredictionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        'prediction_type', 'prediction_correct'
    ]
    search_fields = ['prediction_result']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """
        Filter based on user role and jurisdiction
        """
        user = self.request.user
        queryset = ModelPrediction.objects.select_related(
            'model', 'related_user', 'related_land_parcel'
        )
        
        # Apply jurisdiction-based filtering
        if user.user_type in ['VRO', 'TAHSILDAR', 'RDO']:
            jurisdiction_filter = user.get_jurisdiction_filter()
            if jurisdiction_filter:
                # Filter by land parcels in jurisdiction
                from apps.land_registry.models import LandParcel
                jurisdiction_parcels = LandParcel.objects.all()
                
                if 'village_code' in jurisdiction_filter:
                    jurisdiction_parcels = jurisdiction_parcels.filter(
                        survey_number__village__code=jurisdiction_filter['village_code']
                    )
                elif 'taluk_code' in jurisdiction_filter:
                    jurisdiction_parcels = jurisdiction_parcels.filter(
                        survey_number__village__taluk__code=jurisdiction_filter['taluk_code']
                    )
                elif 'revenue_division_code' in jurisdiction_filter:
                    jurisdiction_parcels = jurisdiction_parcels.filter(
                        survey_number__village__taluk__revenue_division__code=jurisdiction_filter['revenue_division_code']
                    )
                
                queryset = queryset.filter(
                    related_land_parcel__in=jurisdiction_parcels
                )
        
        # Admin and vigilance see all predictions
        elif user.user_type in ['ADMIN', 'VIGILANCE']:
            pass
        
        # Regular users see predictions related to their data
        elif user.user_type in ['LAND_OWNER', 'NOMINEE']:
            queryset = queryset.filter(related_user=user)
        
        return queryset


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def trigger_fraud_assessment(request):
    """
    Trigger fraud risk assessment for a transaction
    """
    user = request.user
    
    # Check permissions
    if user.user_type not in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']:
        return Response(
            {'error': 'You do not have permission to trigger fraud assessment'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    assessment_type = request.data.get('assessment_type')
    related_object_type = request.data.get('related_object_type')
    related_object_id = request.data.get('related_object_id')
    
    if not all([assessment_type, related_object_type, related_object_id]):
        return Response(
            {'error': 'assessment_type, related_object_type, and related_object_id are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Trigger async fraud assessment
        task_id = assess_fraud_risk.delay(
            assessment_type=assessment_type,
            related_object_type=related_object_type,
            related_object_id=related_object_id,
            triggered_by=user.id
        )
        
        return Response({
            'message': 'Fraud risk assessment triggered successfully',
            'task_id': str(task_id)
        }, status=status.HTTP_202_ACCEPTED)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# Temporarily comment out trigger_document_analysis as analyze_document task doesn't exist
# @api_view(['POST'])
# @permission_classes([permissions.IsAuthenticated])
# def trigger_document_analysis(request):
#     """
#     Trigger document analysis for fake detection
#     """
#     user = request.user
#     
#     # Check permissions
#     if user.user_type not in ['VRO', 'TAHSILDAR', 'RDO', 'ADMIN']:
#         return Response(
#             {'error': 'You do not have permission to trigger document analysis'},
#             status=status.HTTP_403_FORBIDDEN
#         )
#     
#     document_id = request.data.get('document_id')
#     document_type = request.data.get('document_type')
#     
#     if not document_id:
#         return Response(
#             {'error': 'document_id is required'},
#             status=status.HTTP_400_BAD_REQUEST
#         )
#     
#     try:
#         # Trigger async document analysis
#         task_id = analyze_document.delay(
#             document_id=document_id,
#             document_type=document_type,
#             triggered_by=user.id
#         )
#         
#         return Response({
#             'message': 'Document analysis triggered successfully',
#             'task_id': str(task_id)
#         }, status=status.HTTP_202_ACCEPTED)
#         
#     except Exception as e:
#         return Response(
#             {'error': str(e)},
#             status=status.HTTP_500_INTERNAL_SERVER_ERROR
#         )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def trigger_anomaly_detection(request):
    """
    Trigger anomaly detection
    """
    user = request.user
    
    # Only admin can trigger anomaly detection
    if user.user_type != 'ADMIN':
        return Response(
            {'error': 'Only admin can trigger anomaly detection'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    anomaly_type = request.data.get('anomaly_type')
    time_period = request.data.get('time_period', '30d')  # Default 30 days
    
    if not anomaly_type:
        return Response(
            {'error': 'anomaly_type is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Trigger async anomaly detection
        task_id = detect_anomalies.delay(
            anomaly_type=anomaly_type,
            time_period=time_period,
            triggered_by=user.id
        )
        
        return Response({
            'message': 'Anomaly detection triggered successfully',
            'task_id': str(task_id)
        }, status=status.HTTP_202_ACCEPTED)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def submit_learning_feedback(request):
    """
    Submit feedback for improving AI models
    """
    user = request.user
    prediction_id = request.data.get('prediction_id')
    feedback_type = request.data.get('feedback_type')
    human_assessment = request.data.get('human_assessment')
    confidence_rating = request.data.get('confidence_rating')
    
    if not all([prediction_id, feedback_type, human_assessment]):
        return Response(
            {'error': 'prediction_id, feedback_type, and human_assessment are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Get prediction
        prediction = get_object_or_404(ModelPrediction, id=prediction_id)
        
        # Create feedback
        feedback = LearningFeedback.objects.create(
            prediction=prediction,
            feedback_type=feedback_type,
            human_assessment=human_assessment,
            confidence_rating=confidence_rating,
            feedback_provider=user
        )
        
        return Response({
            'message': 'Learning feedback submitted successfully',
            'feedback_id': str(feedback.id)
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def ai_statistics(request):
    """
    Get AI engine statistics
    """
    user = request.user
    
    # Check permissions
    if user.user_type not in ['ADMIN', 'VIGILANCE']:
        return Response(
            {'error': 'You do not have permission to view AI statistics'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Get statistics
    stats = {
        'fraud_assessments': {
            'total': FraudRiskAssessment.objects.count(),
            'high_risk': FraudRiskAssessment.objects.filter(risk_level__in=['HIGH', 'CRITICAL']).count(),
            'pending_review': FraudRiskAssessment.objects.filter(human_review_required=True).count(),
        },
        'document_analyses': {
            'total': DocumentAnalysis.objects.count(),
            'fake_suspected': DocumentAnalysis.objects.filter(is_fake_suspected=True).count(),
            'verified': DocumentAnalysis.objects.filter(human_verified=True).count(),
        },
        'anomalies': {
            'total': AnomalyDetection.objects.count(),
            'critical': AnomalyDetection.objects.filter(severity_level='CRITICAL').count(),
            'under_review': AnomalyDetection.objects.filter(status='UNDER_REVIEW').count(),
        },
        'models': {
            'total': PredictionModel.objects.count(),
            'active': PredictionModel.objects.filter(is_active=True).count(),
            'production': PredictionModel.objects.filter(is_production=True).count(),
        }
    }
    
    return Response(stats)
