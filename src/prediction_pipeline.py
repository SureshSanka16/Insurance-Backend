"""
Complete Prediction Pipeline
Demonstrates combined fraud and anomaly detection for claim risk assessment

This module provides a high-level interface for risk prediction that combines:
1. XGBoost fraud detection (supervised learning)
2. IsolationForest anomaly detection (unsupervised learning)
3. Combined risk classification logic
"""

import joblib
import json
from typing import Dict, Tuple
from src.feature_engineering import FeatureEngineer


class CombinedRiskPredictor:
    """
    Combined fraud and anomaly detection pipeline
    
    Provides a unified interface for risk assessment using two complementary models:
    - Fraud Model: Trained XGBoost classifier for known fraud patterns
    - Anomaly Model: IsolationForest for detecting unusual patterns
    """
    
    def __init__(self,
                 fraud_model_path: str = 'models/fraud_model.pkl',
                 anomaly_model_path: str = 'models/anomaly_model.pkl',
                 policy_path: str = 'config/policy.json'):
        """
        Initialize the combined predictor
        
        Args:
            fraud_model_path: Path to trained fraud model
            anomaly_model_path: Path to trained anomaly model
            policy_path: Path to policy configuration
        """
        
        print("Initializing Combined Risk Predictor...")
        
        # Load fraud model
        try:
            self.fraud_model = joblib.load(fraud_model_path)
            print("✓ Fraud model loaded")
        except FileNotFoundError:
            raise Exception(f"Fraud model not found at {fraud_model_path}")
        
        # Load anomaly model
        try:
            self.anomaly_model = joblib.load(anomaly_model_path)
            self.anomaly_enabled = True
            print("✓ Anomaly model loaded")
        except FileNotFoundError:
            self.anomaly_model = None
            self.anomaly_enabled = False
            print("⚠ Anomaly model not found - running in fraud-only mode")
        
        # Load feature engineer
        self.feature_engineer = FeatureEngineer(policy_path)
        
        print("✓ Combined risk predictor ready")
    
    def predict(self, claim: Dict) -> Dict:
        """
        Predict risk for a claim using combined models
        
        Args:
            claim: Claim dictionary with required fields
            
        Returns:
            Dictionary containing:
            - fraud_score: Probability of fraud (0-1)
            - anomaly_flag: -1 (anomaly), 1 (normal), 0 (not available)
            - anomaly_score: Anomaly score (lower = more anomalous)
            - risk_level: Combined risk classification
            - features: Extracted features used for prediction
        """
        
        # Extract features
        features = self.feature_engineer.extract_features(claim)
        feature_vector = self.feature_engineer.get_feature_vector(claim)
        
        # ==================================================
        # STEP 1: Fraud Detection (XGBoost)
        # ==================================================
        fraud_proba = self.fraud_model.predict_proba([feature_vector])[0]
        fraud_score = float(fraud_proba[1])  # Probability of fraud class
        
        # ==================================================
        # STEP 2: Anomaly Detection (IsolationForest)
        # ==================================================
        anomaly_flag = 0
        anomaly_score = 0.0
        
        if self.anomaly_enabled:
            # Predict: 1 = normal, -1 = anomaly
            anomaly_flag = int(self.anomaly_model.predict([feature_vector])[0])
            # Decision function: Lower scores = more anomalous
            anomaly_score = float(self.anomaly_model.decision_function([feature_vector])[0])
        
        # ==================================================
        # STEP 3: Combined Risk Classification
        # ==================================================
        risk_level = self._classify_combined_risk(fraud_score, anomaly_flag)
        
        return {
            'fraud_score': round(fraud_score, 4),
            'anomaly_flag': anomaly_flag,
            'anomaly_score': round(anomaly_score, 4),
            'risk_level': risk_level,
            'features': features
        }
    
    def _classify_combined_risk(self, fraud_score: float, anomaly_flag: int) -> str:
        """
        Combined Risk Classification Logic
        
        Priority order:
        1. Critical Investigation Required:
           - Both high fraud score (>0.7) AND anomaly detected (-1)
           - Requires immediate manual review
        
        2. High Risk:
           - Fraud score > 0.7 but no anomaly
           - Strong fraud indicators
        
        3. Medium Risk:
           - Fraud score between 0.4 and 0.7
           - Moderate fraud indicators
        
        4. Medium Risk (Anomalous Pattern Detected):
           - Low fraud score (<0.4) but anomaly detected
           - Unusual pattern but may be legitimate
        
        5. Low Risk:
           - Fraud score < 0.4 and no anomaly
           - Approval candidate
        """
        
        # Critical: Both high fraud and anomaly
        if fraud_score > 0.7 and anomaly_flag == -1:
            return "Critical Investigation Required"
        
        # High fraud score
        if fraud_score > 0.7:
            return "High Risk"
        
        # Medium fraud score
        if fraud_score > 0.4:
            return "Medium Risk"
        
        # Anomaly with low fraud score
        if anomaly_flag == -1:
            return "Medium Risk (Anomalous Pattern Detected)"
        
        # Low risk
        return "Low Risk"
    
    def batch_predict(self, claims: list) -> list:
        """
        Predict risk for multiple claims
        
        Args:
            claims: List of claim dictionaries
            
        Returns:
            List of prediction dictionaries
        """
        results = []
        for claim in claims:
            try:
                result = self.predict(claim)
                result['claim_id'] = claim.get('claim_id', 'unknown')
                results.append(result)
            except Exception as e:
                results.append({
                    'claim_id': claim.get('claim_id', 'unknown'),
                    'error': str(e)
                })
        
        return results


def demo_prediction_pipeline():
    """
    Demonstration of the complete prediction pipeline
    """
    
    # Sample claims for testing
    test_claims = [
        {
            # Low risk claim
            "claim_id": "CLM-LOW-001",
            "claim_amount": 45000,
            "policy_start_date": "2023-01-01",
            "claim_date": "2024-06-15",
            "discharge_date": "2024-06-10",
            "claim_submission_date": "2024-06-15",
            "hospital_name": "Apollo Hospitals",
            "room_rent_per_day": 3000,
            "diagnosis": "Acute Appendicitis",
            "treatment": "Appendectomy",
            "num_previous_claims": 1,
            "days_since_last_claim": 180,
            "pre_existing_condition": False,
            "duplicate_invoice": False
        },
        {
            # High risk claim
            "claim_id": "CLM-HIGH-001",
            "claim_amount": 350000,
            "policy_start_date": "2024-05-01",
            "claim_date": "2024-05-20",
            "discharge_date": "2024-05-15",
            "claim_submission_date": "2024-06-01",
            "hospital_name": "Unknown Clinic",
            "room_rent_per_day": 12000,
            "diagnosis": "Complex Surgery",
            "treatment": "Multiple Procedures",
            "num_previous_claims": 5,
            "days_since_last_claim": 10,
            "pre_existing_condition": True,
            "duplicate_invoice": True
        }
    ]
    
    try:
        # Initialize predictor
        predictor = CombinedRiskPredictor()
        
        print("\n" + "="*60)
        print("COMBINED RISK PREDICTION PIPELINE DEMO")
        print("="*60)
        
        # Process each claim
        for claim in test_claims:
            print(f"\n{'='*60}")
            print(f"Processing Claim: {claim['claim_id']}")
            print(f"{'='*60}")
            
            result = predictor.predict(claim)
            
            print(f"\nFraud Score: {result['fraud_score']:.4f}")
            print(f"Anomaly Flag: {result['anomaly_flag']} (-1=anomaly, 1=normal, 0=n/a)")
            print(f"Anomaly Score: {result['anomaly_score']:.4f}")
            print(f"Risk Level: {result['risk_level']}")
            
            # Risk interpretation
            print(f"\nInterpretation:")
            if result['risk_level'] == "Critical Investigation Required":
                print("  ⚠ CRITICAL: Both fraud and anomaly detected")
                print("  → Immediate manual investigation required")
            elif result['risk_level'] == "High Risk":
                print("  ⚠ High fraud probability detected")
                print("  → Manual review recommended")
            elif "Anomalous" in result['risk_level']:
                print("  ⚠ Unusual pattern detected but low fraud score")
                print("  → May be legitimate but requires review")
            elif result['risk_level'] == "Medium Risk":
                print("  ⚠ Moderate fraud indicators")
                print("  → Approve with caution")
            else:
                print("  ✓ Low risk - likely legitimate claim")
        
        print("\n" + "="*60)
        print("Pipeline demonstration completed")
        print("="*60)
        
    except Exception as e:
        print(f"\nError: {e}")
        print("\nPlease ensure you have:")
        print("1. Trained fraud model: python models/train_fraud_model.py")
        print("2. Trained anomaly model: python models/train_anomaly_model.py")


if __name__ == "__main__":
    demo_prediction_pipeline()
