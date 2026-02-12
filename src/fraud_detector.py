"""
Fraud Detection Module
Uses trained XGBoost model to predict fraud probability
Combined with IsolationForest for anomaly detection
"""

import joblib
import numpy as np
from typing import Dict, Tuple
from src.feature_engineering import FeatureEngineer


class FraudDetector:
    """
    Combined fraud and anomaly detection using trained ML models
    """
    
    def __init__(self, model_path: str = 'models/fraud_model.pkl',
                 anomaly_model_path: str = 'models/anomaly_model.pkl',
                 policy_path: str = 'config/policy.json'):
        """Load trained fraud detection and anomaly detection models"""
        try:
            # Load fraud model
            self.model = joblib.load(model_path)
            self.feature_engineer = FeatureEngineer(policy_path)
            print("✓ Fraud detection model loaded successfully")
            
            # Load anomaly model
            try:
                self.anomaly_model = joblib.load(anomaly_model_path)
                self.anomaly_enabled = True
                print("✓ Anomaly detection model loaded successfully")
            except FileNotFoundError:
                self.anomaly_model = None
                self.anomaly_enabled = False
                print("⚠ Anomaly model not found - running in fraud-only mode")
                
        except FileNotFoundError:
            raise Exception(
                "Fraud model not found. Please run 'models/train_fraud_model.py' first."
            )
    
    def predict_fraud(self, claim: Dict) -> Tuple[float, str, Dict, int, float]:
        """
        Predict fraud probability and anomaly status for a claim
        
        Args:
            claim: Claim JSON object
            
        Returns:
            (fraud_score, risk_level, features_used, anomaly_flag, anomaly_score)
            
        anomaly_flag:
            -1: Anomaly detected
             1: Normal claim
             0: Anomaly detection not available
             
        anomaly_score:
            Lower scores indicate higher anomaly likelihood
        """
        
        # Extract features
        features = self.feature_engineer.extract_features(claim)
        feature_vector = self.feature_engineer.get_feature_vector(claim)
        
        # Predict fraud probability
        fraud_proba = self.model.predict_proba([feature_vector])[0]
        fraud_score = fraud_proba[1]  # Probability of fraud class
        
        # Predict anomaly if model is available
        anomaly_flag = 0
        anomaly_score = 0.0
        
        if self.anomaly_enabled:
            anomaly_flag = int(self.anomaly_model.predict([feature_vector])[0])
            anomaly_score = float(self.anomaly_model.decision_function([feature_vector])[0])
        
        # Classify risk level using combined logic
        risk_level = self._classify_combined_risk(fraud_score, anomaly_flag)
        
        return fraud_score, risk_level, features, anomaly_flag, anomaly_score
    
    def _classify_risk(self, fraud_score: float) -> str:
        """
        Classify risk level based on fraud score only (legacy method)
        
        Rules:
        - > 0.7: High Risk (Manual Review)
        - 0.4-0.7: Medium Risk
        - < 0.4: Low Risk
        """
        if fraud_score > 0.7:
            return "High Risk"
        elif fraud_score >= 0.4:
            return "Medium Risk"
        else:
            return "Low Risk"
    
    def _classify_combined_risk(self, fraud_score: float, anomaly_flag: int) -> str:
        """
        Classify risk level using combined fraud and anomaly detection
        
        Combined Risk Logic:
        - If fraud_score > 0.7 AND anomaly_flag == -1:
            → "Critical Investigation Required"
        - If fraud_score > 0.7:
            → "High Risk"
        - If fraud_score > 0.4:
            → "Medium Risk"
        - If anomaly_flag == -1:
            → "Medium Risk (Anomalous Pattern Detected)"
        - Otherwise:
            → "Low Risk"
        """
        # Critical case: Both high fraud score and anomaly detected
        if fraud_score > 0.7 and anomaly_flag == -1:
            return "Critical Investigation Required"
        
        # High fraud score
        if fraud_score > 0.7:
            return "High Risk"
        
        # Medium fraud score
        if fraud_score > 0.4:
            return "Medium Risk"
        
        # Anomaly detected but low fraud score
        if anomaly_flag == -1:
            return "Medium Risk (Anomalous Pattern Detected)"
        
        # Low risk
        return "Low Risk"
    
    def get_fraud_indicators(self, features: Dict, anomaly_flag: int = 0) -> list:
        """
        Extract key fraud and anomaly indicators from features
        """
        indicators = []
        
        # Fraud indicators
        if features.get('blacklisted_hospital', 0) == 1:
            indicators.append("Blacklisted hospital")
        
        if features.get('waiting_period_violation', 0) == 1:
            indicators.append("Waiting period violation")
        
        if features.get('duplicate_invoice_flag', 0) == 1:
            indicators.append("Duplicate invoice detected")
        
        if features.get('claim_amount_ratio', 0) > 1.0:
            indicators.append("Claim exceeds coverage limit")
        
        if features.get('diagnosis_treatment_mismatch', 0) == 1:
            indicators.append("Diagnosis-treatment mismatch")
        
        if features.get('late_submission_flag', 0) == 1:
            indicators.append("Late claim submission")
        
        if features.get('room_rent_exceeded', 0) == 1:
            indicators.append("Room rent limit exceeded")
        
        if features.get('rapid_claim_flag', 0) == 1:
            indicators.append("Rapid successive claims")
        
        if features.get('non_network_hospital', 0) == 1:
            indicators.append("Non-network hospital")
        
        if features.get('hospital_risk_score', 0) > 0.6:
            indicators.append("High-risk hospital")
        
        # Anomaly indicators
        if anomaly_flag == -1:
            # Add anomaly-specific indicators
            if features.get('claim_amount_ratio', 0) > 0.8:
                indicators.append("Anomaly: Unusually high claim amount ratio")
            
            if features.get('days_since_policy_start', 1000) < 30:
                indicators.append("Anomaly: Claim very soon after policy start")
            
            if features.get('num_previous_claims', 0) > 5:
                indicators.append("Anomaly: Unusually high claim frequency")
            
            if features.get('days_since_last_claim', 1000) < 7:
                indicators.append("Anomaly: Claim within days of previous claim")
            
            # Add general anomaly flag if no specific indicators
            if not any("Anomaly:" in ind for ind in indicators):
                indicators.append("Anomaly: Unusual pattern in claim features")
        
        return indicators
        
        return indicators


if __name__ == "__main__":
    # Test fraud and anomaly detection
    
    test_claim = {
        "claim_id": "CLM-001",
        "claim_amount": 85000,
        "policy_start_date": "2024-01-01",
        "claim_date": "2024-06-15",
        "discharge_date": "2024-06-10",
        "claim_submission_date": "2024-06-20",
        "hospital_name": "Apollo Hospitals",
        "room_rent_per_day": 4000,
        "diagnosis": "Acute Appendicitis",
        "treatment": "Appendectomy",
        "num_previous_claims": 1,
        "days_since_last_claim": 120,
        "pre_existing_condition": False,
        "duplicate_invoice": False
    }
    
    try:
        detector = FraudDetector(
            '../models/fraud_model.pkl',
            '../models/anomaly_model.pkl',
            '../config/policy.json'
        )
        
        fraud_score, risk_level, features, anomaly_flag, anomaly_score = detector.predict_fraud(test_claim)
        
        print("Fraud & Anomaly Detection Result:")
        print("="*60)
        print(f"Fraud Score: {fraud_score:.4f}")
        print(f"Anomaly Flag: {anomaly_flag} (-1=anomaly, 1=normal, 0=not available)")
        print(f"Anomaly Score: {anomaly_score:.4f}")
        print(f"Risk Level: {risk_level}")
        
        indicators = detector.get_fraud_indicators(features, anomaly_flag)
        if indicators:
            print(f"\nRisk Indicators ({len(indicators)}):")
            for indicator in indicators:
                print(f"  ⚠ {indicator}")
        else:
            print("\n✓ No risk indicators detected")
        
    except Exception as e:
        print(f"Error: {e}")
        print("\nPlease ensure you have:")
        print("1. Generated the dataset: python data/generate_fraud_dataset.py")
        print("2. Trained fraud model: python models/train_fraud_model.py")
        print("3. Trained anomaly model: python models/train_anomaly_model.py")

