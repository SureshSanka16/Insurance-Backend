"""
Feature Engineering Module for Fraud Detection
Extracts ML features from claim and policy data
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List
import numpy as np


class FeatureEngineer:
    """
    Computes features from claim and policy for fraud detection
    """
    
    def __init__(self, policy_path: str = 'config/policy.json'):
        """Initialize with policy data"""
        with open(policy_path, 'r') as f:
            self.policy = json.load(f)
    
    def extract_features(self, claim: Dict) -> Dict:
        """
        Extract all ML features from claim and policy
        
        Args:
            claim: Claim JSON object
            
        Returns:
            Dictionary of features ready for model prediction
        """
        
        features = {}
        
        # Basic claim amount features
        features['claim_amount'] = claim.get('claim_amount', 0)
        features['coverage_limit'] = self.policy['coverage_limit']
        features['claim_amount_ratio'] = features['claim_amount'] / features['coverage_limit']
        
        # Policy timeline features
        features['days_since_policy_start'] = self._calculate_days_since_policy(
            claim.get('policy_start_date'),
            claim.get('claim_date')
        )
        
        # Waiting period violation
        waiting_period = self.policy['waiting_period_days']
        features['waiting_period_violation'] = int(
            features['days_since_policy_start'] < waiting_period
        )
        
        # Check pre-existing condition
        if claim.get('pre_existing_condition', False):
            pre_existing_waiting = self.policy['pre_existing_waiting_period_days']
            if features['days_since_policy_start'] < pre_existing_waiting:
                features['waiting_period_violation'] = 1
        
        # Claim history features
        features['num_previous_claims'] = claim.get('num_previous_claims', 0)
        features['days_since_last_claim'] = claim.get('days_since_last_claim', 365)
        
        # Hospital features
        hospital_name = claim.get('hospital_name', '')
        features['blacklisted_hospital'] = int(
            hospital_name in self.policy.get('blacklisted_hospitals', [])
        )
        features['non_network_hospital'] = int(
            hospital_name not in self.policy.get('network_hospitals', [])
        )
        
        # Hospital risk score (simulated based on hospital type)
        features['hospital_risk_score'] = self._calculate_hospital_risk(hospital_name)
        
        # Room rent exceeded check
        room_rent = claim.get('room_rent_per_day', 0)
        room_limit = self.policy['room_rent_limit_per_day']
        features['room_rent_exceeded'] = int(room_rent > room_limit)
        
        # Diagnosis-treatment mismatch (simplified check)
        features['diagnosis_treatment_mismatch'] = int(
            self._check_diagnosis_treatment_mismatch(
                claim.get('diagnosis', ''),
                claim.get('treatment', '')
            )
        )
        
        # Duplicate invoice flag
        features['duplicate_invoice_flag'] = int(
            claim.get('duplicate_invoice', False)
        )
        
        # Late submission check
        submission_days = self._calculate_submission_days(
            claim.get('discharge_date'),
            claim.get('claim_submission_date')
        )
        features['late_submission_flag'] = int(
            submission_days > self.policy['claim_submission_days_limit']
        )
        
        # Rapid claim flag
        features['rapid_claim_flag'] = int(
            features['days_since_last_claim'] < 30 and features['num_previous_claims'] > 0
        )
        
        # Claim frequency risk
        features['claim_frequency_risk'] = min(features['num_previous_claims'] / 5.0, 1.0)
        
        return features
    
    def _calculate_days_since_policy(self, policy_start_date: str, claim_date: str) -> int:
        """Calculate days between policy start and claim date"""
        try:
            if not policy_start_date or not claim_date:
                return 180  # Default to 6 months
            
            start = datetime.strptime(policy_start_date, '%Y-%m-%d')
            claim = datetime.strptime(claim_date, '%Y-%m-%d')
            return (claim - start).days
        except:
            return 180
    
    def _calculate_submission_days(self, discharge_date: str, submission_date: str) -> int:
        """Calculate days between discharge and claim submission"""
        try:
            if not discharge_date or not submission_date:
                return 15  # Default to within period
            
            discharge = datetime.strptime(discharge_date, '%Y-%m-%d')
            submission = datetime.strptime(submission_date, '%Y-%m-%d')
            return (submission - discharge).days
        except:
            return 15
    
    def _calculate_hospital_risk(self, hospital_name: str) -> float:
        """Assign risk score to hospital"""
        if hospital_name in self.policy.get('blacklisted_hospitals', []):
            return np.random.uniform(0.8, 1.0)
        elif hospital_name in self.policy.get('network_hospitals', []):
            return np.random.uniform(0.1, 0.3)
        else:
            return np.random.uniform(0.3, 0.6)
    
    def _check_diagnosis_treatment_mismatch(self, diagnosis: str, treatment: str) -> bool:
        """
        Simple heuristic to check diagnosis-treatment mismatch
        In production, this would use NLP/medical ontology
        """
        if not diagnosis or not treatment:
            return False
        
        # Ensure we have strings, not None
        if diagnosis is None or treatment is None:
            return False
        
        # Simple keyword matching (can be enhanced)
        diagnosis_lower = str(diagnosis).lower() if diagnosis else ''
        treatment_lower = str(treatment).lower() if treatment else ''
        
        if not diagnosis_lower or not treatment_lower:
            return False
        
        # Example mismatches
        mismatches = [
            ('cardiac', 'orthopedic'),
            ('fracture', 'cardiac'),
            ('diabetes', 'surgery'),
        ]
        
        for diag_key, treat_key in mismatches:
            if diag_key in diagnosis_lower and treat_key in treatment_lower:
                return True
        
        return False
    
    def get_feature_vector(self, claim: Dict) -> List[float]:
        """
        Get ordered feature vector for model prediction
        
        Returns:
            List of feature values in correct order
        """
        features = self.extract_features(claim)
        
        # Order must match training feature order
        feature_order = [
            'claim_amount',
            'claim_amount_ratio',
            'days_since_policy_start',
            'waiting_period_violation',
            'num_previous_claims',
            'days_since_last_claim',
            'blacklisted_hospital',
            'non_network_hospital',
            'room_rent_exceeded',
            'diagnosis_treatment_mismatch',
            'duplicate_invoice_flag',
            'late_submission_flag',
            'hospital_risk_score',
            'rapid_claim_flag',
            'claim_frequency_risk'
        ]
        
        return [features[key] for key in feature_order]


if __name__ == "__main__":
    # Test feature engineering
    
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
    
    engineer = FeatureEngineer('../config/policy.json')
    features = engineer.extract_features(test_claim)
    
    print("Extracted Features:")
    print("="*60)
    for key, value in features.items():
        print(f"{key:35s}: {value}")
    
    print("\n" + "="*60)
    print("Feature Vector:")
    print("="*60)
    vector = engineer.get_feature_vector(test_claim)
    print(vector)
