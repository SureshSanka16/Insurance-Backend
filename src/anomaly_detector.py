"""
Anomaly Detection Module
Uses IsolationForest to identify anomalous claim patterns

Anomaly detection complements fraud detection by:
- Detecting unusual patterns not captured by supervised fraud model
- Identifying novel fraud techniques
- Flagging claims with unusual feature combinations
- Detecting data quality issues
"""

import joblib
import numpy as np
from typing import Dict, Tuple
from src.feature_engineering import FeatureEngineer


class AnomalyDetector:
    """
    Anomaly detection using IsolationForest model
    """
    
    def __init__(self, model_path: str = 'models/anomaly_model.pkl',
                 policy_path: str = 'config/policy.json'):
        """Load trained anomaly detection model"""
        try:
            self.model = joblib.load(model_path)
            self.feature_engineer = FeatureEngineer(policy_path)
            print("✓ Anomaly detection model loaded successfully")
        except FileNotFoundError:
            raise Exception(
                "Anomaly model not found. Please run 'models/train_anomaly_model.py' first."
            )
    
    def predict_anomaly(self, claim: Dict) -> Tuple[int, float, Dict]:
        """
        Predict if claim is anomalous
        
        Args:
            claim: Claim JSON object
            
        Returns:
            (anomaly_flag, anomaly_score, features_used)
            
        anomaly_flag:
            -1: Anomaly detected
             1: Normal claim
             
        anomaly_score:
            Lower scores indicate higher anomaly likelihood
            Negative scores typically indicate anomalies
        """
        
        # Extract features (same as fraud model)
        features = self.feature_engineer.extract_features(claim)
        feature_vector = self.feature_engineer.get_feature_vector(claim)
        
        # Predict anomaly
        # Returns: 1 = normal, -1 = anomaly
        anomaly_flag = self.model.predict([feature_vector])[0]
        
        # Decision function score (lower = more anomalous)
        anomaly_score = self.model.decision_function([feature_vector])[0]
        
        return int(anomaly_flag), float(anomaly_score), features
    
    def get_anomaly_indicators(self, features: Dict, anomaly_flag: int) -> list:
        """
        Extract indicators explaining why claim is anomalous
        
        These are heuristics based on feature values that commonly
        appear in anomalous claims.
        """
        if anomaly_flag == 1:
            # Normal claim
            return []
        
        indicators = []
        
        # Check for unusual claim amounts
        if features.get('claim_amount_ratio', 0) > 0.8:
            indicators.append("Unusually high claim amount relative to coverage")
        
        # Check for policy age issues
        if features.get('days_since_policy_start', 1000) < 30:
            indicators.append("Claim filed very soon after policy start")
        
        # Check for rapid claims
        if features.get('rapid_claim_flag', 0) == 1:
            indicators.append("Rapid successive claims pattern")
        
        # Check for high claim frequency
        if features.get('num_previous_claims', 0) > 5:
            indicators.append("Unusually high number of previous claims")
        
        # Check for unusual hospital patterns
        if features.get('hospital_risk_score', 0) > 0.7:
            indicators.append("High-risk hospital profile")
        
        # Check for multiple violations
        violation_count = sum([
            features.get('waiting_period_violation', 0),
            features.get('room_rent_exceeded', 0),
            features.get('late_submission_flag', 0),
            features.get('duplicate_invoice_flag', 0),
            features.get('diagnosis_treatment_mismatch', 0)
        ])
        
        if violation_count >= 2:
            indicators.append("Multiple policy violations detected")
        
        # Check for extreme values
        if features.get('claim_amount', 0) > 500000:
            indicators.append("Extremely high claim amount")
        
        if features.get('days_since_last_claim', 1000) < 7:
            indicators.append("Claim filed within days of previous claim")
        
        # If no specific indicators found, provide general message
        if not indicators:
            indicators.append("Unusual pattern in claim features detected")
        
        return indicators


if __name__ == "__main__":
    # Test the anomaly detector
    
    test_claim = {
        "claim_id": "CLM-ANOMALY-TEST",
        "claim_amount": 150000,
        "policy_start_date": "2024-05-01",
        "claim_date": "2024-05-15",  # Only 14 days after policy start
        "discharge_date": "2024-05-10",
        "claim_submission_date": "2024-05-20",
        "hospital_name": "Unknown Hospital",
        "room_rent_per_day": 8000,  # High room rent
        "diagnosis": "Complex Surgery",
        "treatment": "Advanced Procedure",
        "num_previous_claims": 3,
        "days_since_last_claim": 5,  # Very recent previous claim
        "pre_existing_condition": False,
        "duplicate_invoice": False,
        "is_accident": False
    }
    
    try:
        # Initialize detector
        detector = AnomalyDetector(
            '../models/anomaly_model.pkl',
            '../config/policy.json'
        )
        
        print("\n" + "="*60)
        print("Testing Anomaly Detection")
        print("="*60)
        
        # Predict anomaly
        anomaly_flag, anomaly_score, features = detector.predict_anomaly(test_claim)
        
        # Get indicators
        indicators = detector.get_anomaly_indicators(features, anomaly_flag)
        
        # Display results
        print(f"\nClaim ID: {test_claim['claim_id']}")
        print(f"Anomaly Flag: {anomaly_flag} (-1=anomaly, 1=normal)")
        print(f"Anomaly Score: {anomaly_score:.4f} (lower=more anomalous)")
        
        if anomaly_flag == -1:
            print(f"\n⚠ ANOMALY DETECTED")
            if indicators:
                print(f"\nAnomaly Indicators:")
                for indicator in indicators:
                    print(f"  • {indicator}")
        else:
            print(f"\n✓ Normal claim pattern")
        
    except Exception as e:
        print(f"\nError: {e}")
        print("\nPlease ensure you have trained the anomaly model:")
        print("python models/train_anomaly_model.py")
