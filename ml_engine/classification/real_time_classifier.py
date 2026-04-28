"""
Real-time classification engine
"""
import os
import pickle
import numpy as np
from sqlalchemy.orm import Session
from datetime import datetime

from backend.database.connection import SessionLocal
from backend.database.models import Threat, AttackType, AlertSeverity
from backend.services.alert_service import AlertService
from backend.config import settings


class RealTimeClassifier:
    """Real-time packet classification"""
    
    def __init__(self, model_name='random_forest'):
        self.model_name = model_name
        self.model = None
        self.preprocessor = None
        self.db = SessionLocal()
        self.alert_service = AlertService(self.db)
        self.load_model()
    
    def load_model(self):
        """Load trained model and preprocessor"""
        try:
            model_path = os.path.join(settings.MODEL_PATH, f"{self.model_name}.pkl")
            preprocessor_path = os.path.join(settings.MODEL_PATH, "preprocessor.pkl")
            
            # Load preprocessor
            if os.path.exists(preprocessor_path):
                with open(preprocessor_path, 'rb') as f:
                    preprocessor_data = pickle.load(f)
                    self.preprocessor = preprocessor_data.get('scaler')
            
            # Load model
            if os.path.exists(model_path):
                with open(model_path, 'rb') as f:
                    self.model = pickle.load(f)
                print(f"Loaded {self.model_name} model")
            else:
                print(f"Model not found at {model_path}. Using fallback.")
                self.model = None
        except Exception as e:
            print(f"Error loading model: {e}")
            self.model = None
    
    def classify(self, features, source_ip="0.0.0.0", destination_ip="0.0.0.0"):
        """Classify packet features"""
        if self.model is None:
            return None
        
        try:
            # Reshape features if needed
            if len(features.shape) == 1:
                features = features.reshape(1, -1)
            
            # Normalize if preprocessor available
            if self.preprocessor:
                features = self.preprocessor.transform(features)
            
            # Predict
            prediction = self.model.predict(features)[0]
            probabilities = None
            
            # Get probabilities if available
            if hasattr(self.model, 'predict_proba'):
                probabilities = self.model.predict_proba(features)[0]
                confidence = np.max(probabilities)
            else:
                confidence = 0.5  # Default confidence
            
            # Map prediction to attack type
            attack_type = self._map_prediction_to_attack_type(prediction)
            
            # Determine if threat
            is_threat = attack_type != AttackType.NORMAL
            
            # Determine severity
            severity = self._determine_severity(attack_type, confidence)
            
            result = {
                'prediction': int(prediction),
                'attack_type': attack_type,
                'is_threat': is_threat,
                'confidence': float(confidence),
                'severity': severity,
                'probabilities': probabilities.tolist() if probabilities is not None else None
            }
            
            # If threat detected and confidence above threshold, create threat record
            if is_threat and confidence >= settings.PREDICTION_THRESHOLD:
                self._create_threat_record(features, result, source_ip, destination_ip)
            
            return result
            
        except Exception as e:
            print(f"Classification error: {e}")
            return None
    
    def _map_prediction_to_attack_type(self, prediction):
        """Map numeric prediction to AttackType enum"""
        # This mapping depends on your label encoding
        # Adjust based on your dataset
        mapping = {
            0: AttackType.NORMAL,
            1: AttackType.DOS,
            2: AttackType.PROBE,
            3: AttackType.R2L,
            4: AttackType.U2R
        }
        return mapping.get(int(prediction), AttackType.UNKNOWN)
    
    def _determine_severity(self, attack_type, confidence):
        """Determine alert severity"""
        if attack_type == AttackType.NORMAL:
            return AlertSeverity.LOW
        
        # High confidence critical attacks
        if confidence >= 0.9:
            if attack_type in [AttackType.U2R, AttackType.R2L]:
                return AlertSeverity.CRITICAL
            elif attack_type == AttackType.DOS:
                return AlertSeverity.HIGH
            else:
                return AlertSeverity.MEDIUM
        
        # Medium confidence
        elif confidence >= 0.7:
            if attack_type in [AttackType.U2R, AttackType.R2L]:
                return AlertSeverity.HIGH
            else:
                return AlertSeverity.MEDIUM
        
        # Low confidence
        else:
            return AlertSeverity.LOW
    
    def _create_threat_record(self, features, classification_result, source_ip, destination_ip):
        """Create threat record in database and send alerts"""
        try:
            threat = Threat(
                timestamp=datetime.utcnow(),
                attack_type=classification_result['attack_type'],
                severity=classification_result['severity'],
                source_ip=source_ip,
                destination_ip=destination_ip,
                confidence_score=classification_result['confidence'],
                features=str(features.tolist()),
                description=f"Detected {classification_result['attack_type'].value} attack with {classification_result['confidence']:.2%} confidence"
            )
            
            self.db.add(threat)
            self.db.commit()
            self.db.refresh(threat)
            
            # Send alerts
            self.alert_service.send_email_alert(threat)
            self.alert_service.create_web_alert(threat)
            
            print(f"Threat recorded: {threat.attack_type.value} (ID: {threat.id})")
            
        except Exception as e:
            print(f"Error creating threat record: {e}")
            self.db.rollback()

