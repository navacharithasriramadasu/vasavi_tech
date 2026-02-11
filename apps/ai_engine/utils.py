"""
Utility functions for AI Engine operations
"""

import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import pytesseract
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import re
import hashlib


def preprocess_image_for_ocr(image_path):
    """
    Preprocess image to improve OCR accuracy
    """
    try:
        # Read image
        image = cv2.imread(str(image_path))
        
        if image is None:
            return None
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
        
        # Noise reduction
        denoised = cv2.medianBlur(thresh, 3)
        
        # Enhance contrast
        enhanced = cv2.equalizeHist(denoised)
        
        return enhanced
        
    except Exception as e:
        print(f"Error preprocessing image: {e}")
        return None


def extract_text_with_confidence(image_path, language='eng'):
    """
    Extract text using OCR with confidence scores
    """
    try:
        # Preprocess image
        processed_image = preprocess_image_for_ocr(image_path)
        
        if processed_image is None:
            return {'text': '', 'confidence': 0.0}
        
        # Configure Tesseract
        config = r'--oem 3 --psm 6'
        
        # Extract text with confidence
        data = pytesseract.image_to_data(
            processed_image, 
            lang=language, 
            config=config,
            output_type=pytesseract.Output.DICT
        )
        
        # Calculate average confidence
        confidences = [int(item['conf']) for item in data if int(item['conf']) > 0]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        
        # Extract text
        text = ' '.join([item['text'] for item in data if int(item['conf']) > 0])
        
        return {
            'text': text.strip(),
            'confidence': avg_confidence,
            'word_details': data
        }
        
    except Exception as e:
        print(f"Error extracting text: {e}")
        return {'text': '', 'confidence': 0.0}


def analyze_font_characteristics(image_path):
    """
    Analyze font characteristics in document
    """
    try:
        # Read image
        image = cv2.imread(str(image_path))
        if image is None:
            return {}
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Detect text regions
        text_regions = detect_text_regions(gray)
        
        font_analysis = {
            'font_consistency': 0.8,  # Mock value
            'font_types': ['Times New Roman', 'Arial'],  # Mock detection
            'font_size_variance': 0.1,  # Mock value
            'suspicious_fonts': [],
            'character_spacing': 1.0,  # Mock value
            'line_height_variance': 0.05  # Mock value
        }
        
        # Check for suspicious fonts
        suspicious_fonts = ['Comic Sans', 'Brush Script', 'Papyrus']
        # In production, would use actual font detection
        font_analysis['suspicious_fonts'] = suspicious_fonts[:2]  # Mock detection
        
        return font_analysis
        
    except Exception as e:
        print(f"Error analyzing fonts: {e}")
        return {}


def analyze_seal_characteristics(image_path):
    """
    Analyze seal/stamp characteristics
    """
    try:
        # Read image
        image = cv2.imread(str(image_path))
        if image is None:
            return {}
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Detect circular objects (seals)
        circles = cv2.HoughCircles(
            gray, cv2.HOUGH_GRADIENT, dp=1, minDist=100,
            param1=50, param2=30, minRadius=20, maxRadius=100
        )
        
        seal_analysis = {
            'seal_present': len(circles[0]) > 0 if circles is not None else False,
            'seal_count': len(circles[0]) if circles is not None else 0,
            'seal_positions': [],
            'seal_clarity': 0.7,  # Mock value
            'seal_authenticity': 0.8,  # Mock value
            'seal_size_variance': 0.1,  # Mock value
            'seal_color_analysis': 'blue_black'  # Mock analysis
        }
        
        if circles is not None:
            for i in circles[0][:5]:  # Limit to 5 seals
                x, y, r = i
                seal_analysis['seal_positions'].append({
                    'x': int(x), 'y': int(y), 'radius': int(r)
                })
        
        return seal_analysis
        
    except Exception as e:
        print(f"Error analyzing seals: {e}")
        return {}


def analyze_signature_characteristics(image_path):
    """
    Analyze signature characteristics
    """
    try:
        # Read image
        image = cv2.imread(str(image_path))
        if image is None:
            return {}
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Detect signature regions (mock implementation)
        # In production, would use more sophisticated signature detection
        signature_analysis = {
            'signature_present': True,  # Mock detection
            'signature_count': 1,
            'signature_positions': [{'x': 100, 'y': 200, 'width': 150, 'height': 50}],  # Mock
            'signature_consistency': 0.8,  # Mock value
            'signature_pressure': 0.7,  # Mock value
            'signature_flow': 0.9,  # Mock value
            'pen_lifts': 2,  # Mock value
            'signature_speed': 'normal'  # Mock analysis
        }
        
        return signature_analysis
        
    except Exception as e:
        print(f"Error analyzing signatures: {e}")
        return {}


def analyze_paper_quality(image_path):
    """
    Analyze paper quality characteristics
    """
    try:
        # Read image
        image = cv2.imread(str(image_path))
        if image is None:
            return {}
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Calculate texture and quality metrics
        paper_analysis = {
            'paper_type': 'bond',  # Mock detection
            'paper_texture': 0.8,  # Mock value
            'paper_color': 'white',  # Mock detection
            'watermark_present': False,  # Mock detection
            'aging_consistent': 0.9,  # Mock value
            'surface_roughness': 0.2,  # Mock value
            'brightness_uniformity': 0.85,  # Mock value
            'stain_analysis': 'none'  # Mock analysis
        }
        
        # Calculate brightness uniformity
        mean_brightness = np.mean(gray)
        std_brightness = np.std(gray)
        paper_analysis['brightness_uniformity'] = 1.0 - (std_brightness / mean_brightness) if mean_brightness > 0 else 0
        
        return paper_analysis
        
    except Exception as e:
        print(f"Error analyzing paper quality: {e}")
        return {}


def detect_text_regions(image):
    """
    Detect text regions in image
    """
    try:
        # Use MSER to detect text regions
        mser = cv2.MSER_create()
        mser.setDelta(4)
        mser.setMinArea(10)
        mser.setMaxArea(2000)
        
        regions, _ = mser.detectRegions(image, None)
        
        # Filter regions based on aspect ratio
        text_regions = []
        for region in regions:
            x, y, w, h = cv2.boundingRect(region)
            aspect_ratio = w / h if h > 0 else 0
            
            # Text typically has aspect ratio between 0.1 and 10
            if 0.1 <= aspect_ratio <= 10 and w > 20 and h > 10:
                text_regions.append((x, y, w, h))
        
        return text_regions
        
    except Exception as e:
        print(f"Error detecting text regions: {e}")
        return []


def calculate_document_similarity(text1, text2):
    """
    Calculate similarity between two document texts
    """
    try:
        # Create TF-IDF vectors
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform([text1, text2])
        
        # Calculate cosine similarity
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        
        return float(similarity)
        
    except Exception as e:
        print(f"Error calculating similarity: {e}")
        return 0.0


def detect_digital_manipulation(image_path):
    """
    Detect digital manipulation in document
    """
    try:
        # Read image
        image = cv2.imread(str(image_path))
        if image is None:
            return {}
        
        # Error Level Analysis (ELA)
        ela_image = calculate_ela(image)
        
        # Calculate ELA statistics
        mean_ela = np.mean(ela_image)
        std_ela = np.std(ela_image)
        
        manipulation_analysis = {
            'digital_manipulation_detected': False,
            'manipulation_probability': 0.0,
            'ela_mean': float(mean_ela),
            'ela_std': float(std_ela),
            'compression_inconsistencies': [],
            'edge_analysis': 'normal',
            'noise_analysis': 'normal'
        }
        
        # Check for manipulation indicators
        if std_ela > 15:  # High variance suggests manipulation
            manipulation_analysis['digital_manipulation_detected'] = True
            manipulation_analysis['manipulation_probability'] = min(std_ela / 20, 1.0)
        
        return manipulation_analysis
        
    except Exception as e:
        print(f"Error detecting manipulation: {e}")
        return {}


def calculate_ela(image):
    """
    Calculate Error Level Analysis (ELA)
    """
    try:
        # Save image with known quality
        temp_filename = 'temp_ela.jpg'
        cv2.imwrite(temp_filename, image, [cv2.IMWRITE_JPEG_QUALITY, 75])
        
        # Read compressed image
        compressed = cv2.imread(temp_filename)
        
        # Calculate absolute difference
        ela = cv2.absdiff(image, compressed)
        
        # Convert to grayscale
        ela_gray = cv2.cvtColor(ela, cv2.COLOR_BGR2GRAY)
        
        # Clean up
        import os
        os.remove(temp_filename)
        
        return ela_gray
        
    except Exception as e:
        print(f"Error calculating ELA: {e}")
        return np.zeros_like(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY))


def extract_document_features(image_path):
    """
    Extract comprehensive features from document
    """
    try:
        # Extract text
        ocr_result = extract_text_with_confidence(image_path)
        
        # Analyze various components
        font_analysis = analyze_font_characteristics(image_path)
        seal_analysis = analyze_seal_characteristics(image_path)
        signature_analysis = analyze_signature_characteristics(image_path)
        paper_analysis = analyze_paper_quality(image_path)
        manipulation_analysis = detect_digital_manipulation(image_path)
        
        features = {
            'text_extraction': ocr_result,
            'font_analysis': font_analysis,
            'seal_analysis': seal_analysis,
            'signature_analysis': signature_analysis,
            'paper_analysis': paper_analysis,
            'manipulation_analysis': manipulation_analysis,
            'overall_quality_score': calculate_overall_quality_score(
                ocr_result, font_analysis, seal_analysis, 
                signature_analysis, paper_analysis, manipulation_analysis
            )
        }
        
        return features
        
    except Exception as e:
        print(f"Error extracting features: {e}")
        return {}


def calculate_overall_quality_score(ocr_result, font_analysis, seal_analysis, 
                                signature_analysis, paper_analysis, manipulation_analysis):
    """
    Calculate overall document quality score
    """
    try:
        scores = []
        
        # OCR quality score
        if ocr_result['confidence'] > 0:
            scores.append(min(ocr_result['confidence'] / 100, 1.0))
        
        # Font consistency score
        if 'font_consistency' in font_analysis:
            scores.append(font_analysis['font_consistency'])
        
        # Seal authenticity score
        if 'seal_authenticity' in seal_analysis:
            scores.append(seal_analysis['seal_authenticity'])
        
        # Signature consistency score
        if 'signature_consistency' in signature_analysis:
            scores.append(signature_analysis['signature_consistency'])
        
        # Paper quality score
        if 'paper_texture' in paper_analysis:
            scores.append(paper_analysis['paper_texture'])
        
        # Digital authenticity score
        if manipulation_analysis.get('digital_manipulation_detected', False):
            scores.append(0.2)  # Low score if manipulation detected
        else:
            scores.append(0.9)
        
        # Calculate average
        if scores:
            return sum(scores) / len(scores)
        else:
            return 0.5
            
    except Exception as e:
        print(f"Error calculating quality score: {e}")
        return 0.5


def train_fake_document_model(training_data):
    """
    Train ML model for fake document detection
    """
    try:
        # Prepare features and labels
        features = []
        labels = []
        
        for doc in training_data:
            feature_vector = extract_feature_vector(doc)
            features.append(feature_vector)
            labels.append(doc['is_fake'])
        
        # Train Isolation Forest
        model = IsolationForest(
            n_estimators=100,
            contamination=0.1,
            random_state=42
        )
        
        model.fit(features)
        
        return model
        
    except Exception as e:
        print(f"Error training model: {e}")
        return None


def extract_feature_vector(document_features):
    """
    Extract feature vector from document features
    """
    try:
        vector = []
        
        # OCR confidence
        if 'text_extraction' in document_features:
            vector.append(document_features['text_extraction']['confidence'] / 100)
        
        # Font consistency
        if 'font_analysis' in document_features:
            vector.append(document_features['font_analysis']['font_consistency'])
        
        # Seal authenticity
        if 'seal_analysis' in document_features:
            vector.append(document_features['seal_analysis']['seal_authenticity'])
        
        # Signature consistency
        if 'signature_analysis' in document_features:
            vector.append(document_features['signature_analysis']['signature_consistency'])
        
        # Paper quality
        if 'paper_analysis' in document_features:
            vector.append(document_features['paper_analysis']['paper_texture'])
        
        # Manipulation detection
        if 'manipulation_analysis' in document_features:
            if document_features['manipulation_analysis']['digital_manipulation_detected']:
                vector.append(0.1)  # Low score for manipulated
            else:
                vector.append(0.9)  # High score for authentic
        
        return vector
        
    except Exception as e:
        print(f"Error extracting feature vector: {e}")
        return []


def predict_document_authenticity(model, document_features):
    """
    Predict document authenticity using trained model
    """
    try:
        feature_vector = extract_feature_vector(document_features)
        
        # Reshape for prediction
        feature_vector = np.array(feature_vector).reshape(1, -1)
        
        # Get anomaly score
        anomaly_score = model.decision_function(feature_vector)[0]
        
        # Convert to probability (lower anomaly score = more authentic)
        authenticity_probability = 1 / (1 + np.exp(-anomaly_score))
        
        return {
            'authenticity_probability': float(authenticity_probability),
            'is_fake_suspected': authenticity_probability < 0.3,
            'anomaly_score': float(anomaly_score)
        }
        
    except Exception as e:
        print(f"Error predicting authenticity: {e}")
        return {
            'authenticity_probability': 0.5,
            'is_fake_suspected': False,
            'anomaly_score': 0.0
        }
