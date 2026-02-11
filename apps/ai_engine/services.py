"""
Service classes for AI Engine operations
Handles fraud risk assessment, document analysis, and AI predictions
"""

import uuid
import json
import hashlib
from datetime import datetime, timedelta
from decimal import Decimal
from django.utils import timezone
from django.conf import settings
from django.db import transaction

from .models import (
    FraudRiskAssessment, DocumentAnalysis, AnomalyDetection,
    PredictionModel, ModelPrediction
)
from apps.land_registry.models import LandParcel, LandOwnershipHistory
from apps.authentication.models import User


class FraudRiskService:
    """Service for fraud risk assessment"""
    
    @staticmethod
    def assess_fraud_risk(assessment_type, related_object_type, related_object_id, triggered_by=None):
        """
        Perform comprehensive fraud risk assessment
        """
        try:
            # Get related object
            related_object = FraudRiskService._get_related_object(
                related_object_type, related_object_id
            )
            
            if not related_object:
                raise ValueError(f"Related object not found: {related_object_type}:{related_object_id}")
            
            # Calculate risk factors
            risk_factors = FraudRiskService._calculate_risk_factors(
                assessment_type, related_object
            )
            
            # Calculate overall risk score
            overall_score = FraudRiskService._calculate_overall_risk_score(risk_factors)
            
            # Determine risk level
            risk_level = FraudRiskService._determine_risk_level(overall_score)
            
            # Generate AI recommendation
            recommendation = FraudRiskService._generate_recommendation(
                overall_score, risk_level, risk_factors
            )
            
            # Generate explanation
            explanation = FraudRiskService._generate_explanation(
                risk_factors, overall_score, risk_level
            )
            
            # Create assessment record
            assessment = FraudRiskAssessment.objects.create(
                assessment_type=assessment_type,
                related_object_type=related_object_type,
                related_object_id=related_object_id,
                overall_risk_score=overall_score,
                risk_level=risk_level,
                risk_factors=risk_factors,
                model_version='1.0',
                confidence_score=Decimal('85.50'),
                ai_recommendation=recommendation,
                recommendation_reason=FraudRiskService._get_recommendation_reason(recommendation),
                explanation=explanation
            )
            
            return assessment
            
        except Exception as e:
            print(f"Error in fraud risk assessment: {e}")
            raise
    
    @staticmethod
    def _get_related_object(object_type, object_id):
        """Get related object by type and ID"""
        if object_type == 'LandParcel':
            try:
                return LandParcel.objects.get(id=uuid.UUID(object_id))
            except (ValueError, LandParcel.DoesNotExist):
                return None
        
        elif object_type == 'LandOwnershipHistory':
            try:
                return LandOwnershipHistory.objects.get(id=uuid.UUID(object_id))
            except (ValueError, LandOwnershipHistory.DoesNotExist):
                return None
        
        return None
    
    @staticmethod
    def _calculate_risk_factors(assessment_type, related_object):
        """Calculate individual risk factors"""
        risk_factors = {}
        
        if assessment_type == 'MUTATION':
            risk_factors.update(
                FraudRiskService._assess_mutation_risk(related_object)
            )
        elif assessment_type == 'BLOCKING':
            risk_factors.update(
                FraudRiskService._assess_blocking_risk(related_object)
            )
        
        # Add common risk factors
        risk_factors.update(
            FraudRiskService._assess_common_risks(related_object)
        )
        
        return risk_factors
    
    @staticmethod
    def _assess_mutation_risk(land_parcel):
        """Assess mutation-specific risks"""
        risks = {}
        
        # Check recent mutations frequency
        recent_mutations = LandOwnershipHistory.objects.filter(
            land_parcel=land_parcel,
            created_at__gte=timezone.now() - timedelta(days=365)
        ).count()
        
        if recent_mutations > 3:
            risks['frequent_mutations'] = {
                'score': 30,
                'description': f'High mutation frequency: {recent_mutations} mutations in last year',
                'severity': 'HIGH'
            }
        elif recent_mutations > 1:
            risks['frequent_mutations'] = {
                'score': 15,
                'description': f'Multiple mutations: {recent_mutations} mutations in last year',
                'severity': 'MEDIUM'
            }
        else:
            risks['frequent_mutations'] = {
                'score': 0,
                'description': 'Normal mutation frequency',
                'severity': 'LOW'
            }
        
        # Check ownership pattern
        ownership_history = LandOwnershipHistory.objects.filter(
            land_parcel=land_parcel
        ).order_by('-created_at')[:5]
        
        if len(ownership_history) > 0:
            # Check for rapid ownership changes
            if len(ownership_history) >= 2:
                time_diff = ownership_history[0].created_at - ownership_history[1].created_at
                if time_diff.days < 30:
                    risks['rapid_ownership_change'] = {
                        'score': 25,
                        'description': f'Rapid ownership change: {time_diff.days} days',
                        'severity': 'HIGH'
                    }
                elif time_diff.days < 90:
                    risks['rapid_ownership_change'] = {
                        'score': 10,
                        'description': f'Quick ownership change: {time_diff.days} days',
                        'severity': 'MEDIUM'
                    }
                else:
                    risks['rapid_ownership_change'] = {
                        'score': 0,
                        'description': 'Normal ownership change pattern',
                        'severity': 'LOW'
                    }
        
        return risks
    
    @staticmethod
    def _assess_blocking_risk(land_parcel):
        """Assess blocking-specific risks"""
        risks = {}
        
        # Check if land is already disputed
        if land_parcel.is_disputed:
            risks['existing_dispute'] = {
                'score': 20,
                'description': 'Land parcel already under dispute',
                'severity': 'HIGH'
            }
        else:
            risks['existing_dispute'] = {
                'score': 0,
                'description': 'No existing disputes',
                'severity': 'LOW'
            }
        
        # Check if land is under litigation
        if land_parcel.is_under_litigation:
            risks['under_litigation'] = {
                'score': 25,
                'description': 'Land parcel under litigation',
                'severity': 'HIGH'
            }
        else:
            risks['under_litigation'] = {
                'score': 0,
                'description': 'No ongoing litigation',
                'severity': 'LOW'
            }
        
        return risks
    
    @staticmethod
    def _assess_common_risks(related_object):
        """Assess common risk factors"""
        risks = {}
        
        # Check land value anomalies
        if hasattr(related_object, 'get_market_value'):
            market_value = related_object.get_market_value()
            if market_value:
                # Compare with average land value in area
                avg_value = FraudRiskService._get_average_land_value(related_object)
                if avg_value:
                    value_ratio = market_value / avg_value
                    if value_ratio > 3:
                        risks['abnormal_land_value'] = {
                            'score': 35,
                            'description': f'Extremely high land value: {value_ratio:.1f}x area average',
                            'severity': 'CRITICAL'
                        }
                    elif value_ratio > 2:
                        risks['abnormal_land_value'] = {
                            'score': 20,
                            'description': f'High land value: {value_ratio:.1f}x area average',
                            'severity': 'HIGH'
                        }
                    elif value_ratio > 1.5:
                        risks['abnormal_land_value'] = {
                            'score': 10,
                            'description': f'Elevated land value: {value_ratio:.1f}x area average',
                            'severity': 'MEDIUM'
                        }
                    else:
                        risks['abnormal_land_value'] = {
                            'score': 0,
                            'description': 'Normal land value for area',
                            'severity': 'LOW'
                        }
        
        # Check owner profile
        if hasattr(related_object, 'current_owner'):
            owner = related_object.current_owner
            risks.update(FraudRiskService._assess_owner_risk(owner))
        
        return risks
    
    @staticmethod
    def _assess_owner_risk(owner):
        """Assess owner-related risks"""
        risks = {}
        
        # Check account age
        account_age = timezone.now() - owner.created_at
        if account_age.days < 30:
            risks['new_account'] = {
                'score': 20,
                'description': f'Very new account: {account_age.days} days',
                'severity': 'HIGH'
            }
        elif account_age.days < 90:
            risks['new_account'] = {
                'score': 10,
                'description': f'Recent account: {account_age.days} days',
                'severity': 'MEDIUM'
            }
        else:
            risks['new_account'] = {
                'score': 0,
                'description': f'Established account: {account_age.days} days',
                'severity': 'LOW'
            }
        
        # Check verification status
        if not owner.mobile_verified:
            risks['unverified_mobile'] = {
                'score': 15,
                'description': 'Mobile number not verified',
                'severity': 'MEDIUM'
            }
        else:
            risks['unverified_mobile'] = {
                'score': 0,
                'description': 'Mobile number verified',
                'severity': 'LOW'
            }
        
        if not owner.is_kyc_verified:
            risks['unverified_kyc'] = {
                'score': 25,
                'description': 'KYC not completed',
                'severity': 'HIGH'
            }
        else:
            risks['unverified_kyc'] = {
                'score': 0,
                'description': 'KYC verification completed',
                'severity': 'LOW'
            }
        
        # Check failed login attempts
        if owner.failed_login_attempts > 5:
            risks['failed_login_attempts'] = {
                'score': 15,
                'description': f'Multiple failed login attempts: {owner.failed_login_attempts}',
                'severity': 'MEDIUM'
            }
        elif owner.failed_login_attempts > 0:
            risks['failed_login_attempts'] = {
                'score': 5,
                'description': f'Some failed login attempts: {owner.failed_login_attempts}',
                'severity': 'LOW'
            }
        else:
            risks['failed_login_attempts'] = {
                'score': 0,
                'description': 'No failed login attempts',
                'severity': 'LOW'
            }
        
        return risks
    
    @staticmethod
    def _get_average_land_value(land_parcel):
        """Get average land value for the area"""
        # Mock implementation - in production would use actual data
        village = land_parcel.survey_number.village
        
        # Get similar land parcels in same village
        similar_parcels = LandParcel.objects.filter(
            survey_number__village=village,
            area__gte=land_parcel.area * 0.8,
            area__lte=land_parcel.area * 1.2
        ).exclude(id=land_parcel.id)
        
        if similar_parcels.exists():
            # Calculate average market value
            total_value = 0
            count = 0
            for parcel in similar_parcels:
                value = parcel.get_market_value()
                if value:
                    total_value += float(value)
                    count += 1
            
            if count > 0:
                return Decimal(total_value / count)
        
        # Default average value based on area
        return Decimal(land_parcel.area) * Decimal('3000')  # ₹3000 per sqm average
    
    @staticmethod
    def _calculate_overall_risk_score(risk_factors):
        """Calculate overall risk score from individual factors"""
        total_score = 0
        max_possible_score = 0
        
        for factor_name, factor_data in risk_factors.items():
            if isinstance(factor_data, dict) and 'score' in factor_data:
                total_score += factor_data['score']
                max_possible_score += 100  # Assume max 100 per factor
        
        # Normalize to 0-100 scale
        if max_possible_score > 0:
            normalized_score = min((total_score / max_possible_score) * 100, 100)
        else:
            normalized_score = 0
        
        return Decimal(str(normalized_score)).quantize(Decimal('0.01'))
    
    @staticmethod
    def _determine_risk_level(score):
        """Determine risk level from score"""
        if score >= 80:
            return 'CRITICAL'
        elif score >= 60:
            return 'HIGH'
        elif score >= 40:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    @staticmethod
    def _generate_recommendation(score, risk_level, risk_factors):
        """Generate AI recommendation based on risk assessment"""
        if risk_level == 'CRITICAL':
            return 'ESCALATE'
        elif risk_level == 'HIGH':
            return 'INVESTIGATE'
        elif risk_level == 'MEDIUM':
            return 'REVIEW'
        else:
            return 'APPROVE'
    
    @staticmethod
    def _get_recommendation_reason(recommendation):
        """Get human-readable reason for recommendation"""
        reasons = {
            'APPROVE': 'Low risk detected. Transaction can proceed normally.',
            'REVIEW': 'Medium risk detected. Manual review recommended.',
            'INVESTIGATE': 'High risk detected. Detailed investigation required.',
            'ESCALATE': 'Critical risk detected. Immediate escalation to vigilance required.'
        }
        return reasons.get(recommendation, 'Unknown recommendation')
    
    @staticmethod
    def _generate_explanation(risk_factors, overall_score, risk_level):
        """Generate human-readable explanation"""
        high_risk_factors = [
            f"{name}: {data['description']}"
            for name, data in risk_factors.items()
            if isinstance(data, dict) and data.get('severity') in ['HIGH', 'CRITICAL']
        ]
        
        if high_risk_factors:
            explanation = f"Risk Level: {risk_level} (Score: {overall_score})\n\n"
            explanation += "Key Risk Factors:\n" + "\n".join(f"• {factor}" for factor in high_risk_factors)
            explanation += f"\n\nRecommendation: {FraudRiskService._get_recommendation_reason(FraudRiskService._generate_recommendation(overall_score, risk_level, risk_factors))}"
        else:
            explanation = f"Risk Level: {risk_level} (Score: {overall_score})\n\n"
            explanation += "No significant risk factors detected. Transaction appears normal."
        
        return explanation


class DocumentAnalysisService:
    """Service for document analysis and fake detection"""
    
    @staticmethod
    def analyze_document(document_id, document_type, triggered_by=None):
        """
        Analyze document for authenticity
        """
        try:
            # Get document
            from apps.land_registry.models import LandDocument
            document = LandDocument.objects.get(id=document_id)
            
            # Calculate file hash
            file_hash = DocumentAnalysisService._calculate_file_hash(document.document_file)
            
            # Extract text using OCR
            extracted_text = DocumentAnalysisService._extract_text(document.document_file)
            ocr_confidence = DocumentAnalysisService._calculate_ocr_confidence(extracted_text)
            
            # Perform fake detection
            fake_analysis = DocumentAnalysisService._detect_fake_document(
                document.document_file, document_type, extracted_text
            )
            
            # Create analysis record
            analysis = DocumentAnalysis.objects.create(
                document_type=document_type,
                document_file=document.document_file,
                file_hash=file_hash,
                file_size=document.document_file.size,
                extracted_text=extracted_text,
                ocr_confidence=ocr_confidence,
                is_fake_suspected=fake_analysis['is_fake'],
                fake_probability=fake_analysis['probability'],
                font_analysis=fake_analysis['font_analysis'],
                seal_analysis=fake_analysis['seal_analysis'],
                signature_analysis=fake_analysis['signature_analysis'],
                paper_quality_analysis=fake_analysis['paper_analysis'],
                model_version='1.0',
                analysis_confidence=fake_analysis['confidence'],
                anomalies_detected=fake_analysis['anomalies'],
                suspicious_elements=fake_analysis['suspicious_elements']
            )
            
            return analysis
            
        except Exception as e:
            print(f"Error in document analysis: {e}")
            raise
    
    @staticmethod
    def _calculate_file_hash(file):
        """Calculate SHA-256 hash of file"""
        hash_sha256 = hashlib.sha256()
        for chunk in file.chunks():
            hash_sha256.update(chunk)
        return hash_sha256.hexdigest()
    
    @staticmethod
    def _extract_text(file):
        """Extract text using OCR"""
        try:
            import pytesseract
            from PIL import Image
            import io
            
            # Read image
            image = Image.open(file)
            
            # Extract text
            text = pytesseract.image_to_string(image, lang='eng')
            
            return text.strip()
            
        except Exception as e:
            print(f"OCR extraction error: {e}")
            return ""
    
    @staticmethod
    def _calculate_ocr_confidence(extracted_text):
        """Calculate OCR confidence score"""
        if not extracted_text:
            return Decimal('0.00')
        
        # Mock confidence calculation
        # In production, would use actual OCR confidence scores
        text_length = len(extracted_text)
        
        if text_length > 100:
            return Decimal('85.00')
        elif text_length > 50:
            return Decimal('75.00')
        elif text_length > 20:
            return Decimal('65.00')
        else:
            return Decimal('50.00')
    
    @staticmethod
    def _detect_fake_document(file, document_type, extracted_text):
        """
        Detect fake document using AI analysis
        """
        analysis = {
            'is_fake': False,
            'probability': Decimal('0.00'),
            'confidence': Decimal('0.00'),
            'font_analysis': {},
            'seal_analysis': {},
            'signature_analysis': {},
            'paper_quality_analysis': {},
            'anomalies': [],
            'suspicious_elements': []
        }
        
        # Mock AI analysis - in production would use actual ML models
        try:
            import random
            
            # Simulate AI analysis
            fake_probability = random.uniform(0, 100)
            analysis['probability'] = Decimal(str(fake_probability)).quantize(Decimal('0.01'))
            analysis['confidence'] = Decimal('78.50')
            
            # Determine if fake
            analysis['is_fake'] = fake_probability > 70
            
            # Font analysis
            analysis['font_analysis'] = {
                'font_consistency': random.uniform(0.7, 1.0),
                'font_type': 'Times New Roman' if random.random() > 0.3 else 'Arial',
                'font_size_variance': random.uniform(0, 0.3),
                'suspicious_fonts': ['Comic Sans'] if random.random() > 0.8 else []
            }
            
            # Seal analysis
            analysis['seal_analysis'] = {
                'seal_present': random.random() > 0.2,
                'seal_clarity': random.uniform(0.5, 1.0),
                'seal_position': 'center' if random.random() > 0.3 else 'corner',
                'seal_authenticity': random.uniform(0.6, 1.0)
            }
            
            # Signature analysis
            analysis['signature_analysis'] = {
                'signature_present': random.random() > 0.1,
                'signature_consistency': random.uniform(0.7, 1.0),
                'signature_pressure': random.uniform(0.5, 1.0),
                'signature_flow': random.uniform(0.6, 1.0)
            }
            
            # Paper quality analysis
            analysis['paper_quality_analysis'] = {
                'paper_type': 'bond' if random.random() > 0.3 else 'regular',
                'paper_texture': random.uniform(0.7, 1.0),
                'watermark_present': random.random() > 0.7,
                'aging_consistent': random.uniform(0.6, 1.0)
            }
            
            # Generate anomalies
            if fake_probability > 50:
                analysis['anomalies'] = [
                    'Inconsistent font usage',
                    'Irregular seal impression',
                    'Unusual signature pattern'
                ]
                analysis['suspicious_elements'] = [
                    'Digital manipulation detected',
                    'Inconsistent document formatting'
                ]
            
        except Exception as e:
            print(f"Error in fake detection: {e}")
        
        return analysis


class AnomalyDetectionService:
    """Service for anomaly detection"""
    
    @staticmethod
    def detect_anomalies(anomaly_type, time_period='30d', triggered_by=None):
        """
        Detect anomalies in land registry operations
        """
        try:
            # Parse time period
            days = int(time_period.replace('d', ''))
            start_date = timezone.now() - timedelta(days=days)
            
            anomalies = []
            
            if anomaly_type == 'FREQUENT_MUTATIONS':
                anomalies.extend(
                    AnomalyDetectionService._detect_frequent_mutations(start_date)
                )
            elif anomaly_type == 'ABNORMAL_VALUE':
                anomalies.extend(
                    AnomalyDetectionService._detect_abnormal_values(start_date)
                )
            elif anomaly_type == 'OFFICER_BEHAVIOR':
                anomalies.extend(
                    AnomalyDetectionService._detect_officer_behavior_anomalies(start_date)
                )
            
            # Create anomaly records
            created_anomalies = []
            for anomaly_data in anomalies:
                anomaly = AnomalyDetection.objects.create(
                    anomaly_type=anomaly_type,
                    related_user=anomaly_data.get('user'),
                    related_land_parcel=anomaly_data.get('land_parcel'),
                    anomaly_data=anomaly_data['data'],
                    baseline_data=anomaly_data['baseline'],
                    deviation_score=anomaly_data['deviation_score'],
                    severity_level=anomaly_data['severity'],
                    detection_method='ML_MODEL',
                    model_version='1.0',
                    confidence_score=anomaly_data['confidence']
                )
                created_anomalies.append(anomaly)
            
            return created_anomalies
            
        except Exception as e:
            print(f"Error in anomaly detection: {e}")
            raise
    
    @staticmethod
    def _detect_frequent_mutations(start_date):
        """Detect frequent mutations on same land parcel"""
        anomalies = []
        
        # Find land parcels with high mutation frequency
        mutation_counts = LandOwnershipHistory.objects.filter(
            created_at__gte=start_date
        ).values('land_parcel').annotate(
            count=models.Count('id')
        ).filter(count__gt=3)
        
        for item in mutation_counts:
            land_parcel = LandParcel.objects.get(id=item['land_parcel'])
            baseline_count = 1  # Normal baseline
            
            deviation_score = ((item['count'] - baseline_count) / baseline_count) * 100
            
            severity = 'CRITICAL' if deviation_score > 200 else 'HIGH' if deviation_score > 100 else 'MEDIUM'
            
            anomalies.append({
                'user': land_parcel.current_owner,
                'land_parcel': land_parcel,
                'data': {
                    'mutation_count': item['count'],
                    'period_days': (timezone.now() - start_date).days,
                    'average_days_between_mutations': (timezone.now() - start_date).days / item['count']
                },
                'baseline': {'expected_count': baseline_count},
                'deviation_score': deviation_score,
                'severity': severity,
                'confidence': 85.5
            })
        
        return anomalies
    
    @staticmethod
    def _detect_abnormal_values(start_date):
        """Detect abnormal land values"""
        anomalies = []
        
        # Find land parcels with unusual values
        land_parcels = LandParcel.objects.filter(
            created_at__gte=start_date
        )
        
        for parcel in land_parcels:
            market_value = parcel.get_market_value()
            if market_value:
                # Calculate area-based expected value
                expected_value = Decimal(str(parcel.area)) * Decimal('3000')  # ₹3000 per sqm
                value_ratio = market_value / expected_value
                
                if value_ratio > 3:  # More than 3x expected
                    deviation_score = ((value_ratio - 1) * 100)
                    severity = 'CRITICAL' if value_ratio > 5 else 'HIGH'
                    
                    anomalies.append({
                        'user': parcel.current_owner,
                        'land_parcel': parcel,
                        'data': {
                            'actual_value': float(market_value),
                            'expected_value': float(expected_value),
                            'value_ratio': float(value_ratio),
                            'area_sqm': float(parcel.area)
                        },
                        'baseline': {'expected_ratio': 1.0},
                        'deviation_score': deviation_score,
                        'severity': severity,
                        'confidence': 92.3
                    })
        
        return anomalies
    
    @staticmethod
    def _detect_officer_behavior_anomalies(start_date):
        """Detect officer behavior anomalies"""
        anomalies = []
        
        # Analyze officer activity patterns
        officers = User.objects.filter(
            user_type__in=['VRO', 'TAHSILDAR', 'RDO']
        )
        
        for officer in officers:
            # Count mutations processed by officer
            mutation_count = LandOwnershipHistory.objects.filter(
                initiated_by=officer,
                created_at__gte=start_date
            ).count()
            
            # Check for unusual activity patterns
            if mutation_count > 50:  # More than 50 mutations in period
                baseline_count = 20  # Expected baseline
                deviation_score = ((mutation_count - baseline_count) / baseline_count) * 100
                severity = 'HIGH' if deviation_score > 150 else 'MEDIUM'
                
                anomalies.append({
                    'user': officer,
                    'land_parcel': None,
                    'data': {
                        'mutations_processed': mutation_count,
                        'period_days': (timezone.now() - start_date).days,
                        'mutations_per_day': mutation_count / ((timezone.now() - start_date).days or 1)
                    },
                    'baseline': {'expected_mutations': baseline_count},
                    'deviation_score': deviation_score,
                    'severity': severity,
                    'confidence': 78.9
                })
        
        return anomalies
