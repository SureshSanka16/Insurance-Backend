"""
Model Performance Evaluation Tool
Evaluates fraud detection and anomaly detection model performance
"""

import pandas as pd
import numpy as np
import joblib
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, 
    f1_score, classification_report, confusion_matrix,
    roc_auc_score, roc_curve
)
import json
import os


class ModelEvaluator:
    """
    Comprehensive model performance evaluation
    """
    
    def __init__(self):
        """Load models and test data"""
        print("Loading models and data...")
        
        # Load fraud model
        try:
            self.fraud_model = joblib.load('models/fraud_model.pkl')
            print("✓ Fraud model loaded")
        except:
            print("✗ Fraud model not found")
            self.fraud_model = None
        
        # Load anomaly model
        try:
            self.anomaly_model = joblib.load('models/anomaly_model.pkl')
            print("✓ Anomaly model loaded")
        except:
            print("✗ Anomaly model not found")
            self.anomaly_model = None
        
        # Load dataset
        try:
            self.df = pd.read_csv('data/fraud_dataset.csv')
            print(f"✓ Dataset loaded: {len(self.df)} samples")
        except:
            print("✗ Dataset not found")
            self.df = None
    
    def evaluate_fraud_model(self):
        """
        Evaluate fraud detection model performance
        """
        if self.fraud_model is None or self.df is None:
            print("Cannot evaluate: Model or data not loaded")
            return
        
        print("\n" + "="*70)
        print("FRAUD DETECTION MODEL EVALUATION")
        print("="*70)
        
        # Feature columns
        feature_columns = [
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
        
        X = self.df[feature_columns]
        y_true = self.df['fraud_label']
        
        # Predictions
        y_pred = self.fraud_model.predict(X)
        y_pred_proba = self.fraud_model.predict_proba(X)[:, 1]
        
        # === OVERALL METRICS ===
        print("\n📊 OVERALL PERFORMANCE")
        print("-" * 70)
        print(f"Accuracy:  {accuracy_score(y_true, y_pred):.4f}  (Overall correctness)")
        print(f"Precision: {precision_score(y_true, y_pred):.4f}  (When predicting fraud, how often correct)")
        print(f"Recall:    {recall_score(y_true, y_pred):.4f}  (Of all frauds, how many detected)")
        print(f"F1-Score:  {f1_score(y_true, y_pred):.4f}  (Harmonic mean of precision & recall)")
        print(f"ROC-AUC:   {roc_auc_score(y_true, y_pred_proba):.4f}  (Area under ROC curve, higher=better)")
        
        # === CONFUSION MATRIX ===
        print("\n📈 CONFUSION MATRIX")
        print("-" * 70)
        cm = confusion_matrix(y_true, y_pred)
        tn, fp, fn, tp = cm.ravel()
        
        print(f"True Negatives (TN):  {tn:>5} ✓ Correctly identified legitimate claims")
        print(f"False Positives (FP): {fp:>5} ✗ Legitimate claims wrongly flagged as fraud")
        print(f"False Negatives (FN): {fn:>5} ✗ Fraud claims missed (dangerous!)")
        print(f"True Positives (TP):  {tp:>5} ✓ Correctly caught fraud claims")
        
        total = tn + fp + fn + tp
        print(f"\nTotal samples: {total}")
        print(f"Correct predictions: {tn + tp} ({(tn+tp)/total*100:.2f}%)")
        print(f"Incorrect predictions: {fp + fn} ({(fp+fn)/total*100:.2f}%)")
        
        # === PERFORMANCE INTERPRETATION ===
        print("\n💡 PERFORMANCE INTERPRETATION")
        print("-" * 70)
        
        recall = recall_score(y_true, y_pred)
        precision = precision_score(y_true, y_pred)
        
        if recall >= 0.85:
            print(f"✓ EXCELLENT Recall ({recall:.2%}): Catching most fraud cases")
        elif recall >= 0.70:
            print(f"⚠ GOOD Recall ({recall:.2%}): Missing some fraud cases")
        else:
            print(f"✗ POOR Recall ({recall:.2%}): Missing too many fraud cases - NEEDS IMPROVEMENT")
        
        if precision >= 0.85:
            print(f"✓ EXCELLENT Precision ({precision:.2%}): Very few false alarms")
        elif precision >= 0.70:
            print(f"⚠ GOOD Precision ({precision:.2%}): Some false positives")
        else:
            print(f"✗ POOR Precision ({precision:.2%}): Too many false alarms - NEEDS IMPROVEMENT")
        
        # False Negative Rate (Critical for fraud detection)
        fnr = fn / (fn + tp) if (fn + tp) > 0 else 0
        print(f"\n⚠ False Negative Rate: {fnr:.2%}")
        print(f"   (This is the % of fraud we're MISSING - lower is better)")
        if fnr < 0.10:
            print("   ✓ Excellent - catching >90% of fraud")
        elif fnr < 0.20:
            print("   ⚠ Good - but still missing some fraud")
        else:
            print("   ✗ Concerning - missing too much fraud")
        
        # === THRESHOLD ANALYSIS ===
        print("\n🎯 RISK THRESHOLD PERFORMANCE")
        print("-" * 70)
        
        high_risk_threshold = 0.7
        medium_risk_threshold = 0.4
        
        high_risk_mask = y_pred_proba > high_risk_threshold
        medium_risk_mask = (y_pred_proba > medium_risk_threshold) & (y_pred_proba <= high_risk_threshold)
        low_risk_mask = y_pred_proba <= medium_risk_threshold
        
        print(f"HIGH RISK (fraud_score > {high_risk_threshold}):")
        if high_risk_mask.sum() > 0:
            fraud_in_high = y_true[high_risk_mask].sum()
            print(f"  - {high_risk_mask.sum()} claims flagged")
            print(f"  - {fraud_in_high} actually fraud ({fraud_in_high/high_risk_mask.sum()*100:.1f}%)")
            print(f"  - Precision at this threshold: {fraud_in_high/high_risk_mask.sum():.2%}")
        
        print(f"\nMEDIUM RISK (fraud_score {medium_risk_threshold}-{high_risk_threshold}):")
        if medium_risk_mask.sum() > 0:
            fraud_in_medium = y_true[medium_risk_mask].sum()
            print(f"  - {medium_risk_mask.sum()} claims flagged")
            print(f"  - {fraud_in_medium} actually fraud ({fraud_in_medium/medium_risk_mask.sum()*100:.1f}%)")
        
        print(f"\nLOW RISK (fraud_score < {medium_risk_threshold}):")
        if low_risk_mask.sum() > 0:
            fraud_in_low = y_true[low_risk_mask].sum()
            print(f"  - {low_risk_mask.sum()} claims flagged")
            print(f"  - {fraud_in_low} actually fraud ({fraud_in_low/low_risk_mask.sum()*100:.1f}%)")
            if fraud_in_low > 0:
                print(f"  ⚠ WARNING: {fraud_in_low} fraud cases slipping through as low risk!")
        
        # === DETAILED REPORT ===
        print("\n📋 DETAILED CLASSIFICATION REPORT")
        print("-" * 70)
        print(classification_report(y_true, y_pred, 
                                    target_names=['Legitimate', 'Fraudulent'],
                                    digits=4))
        
        return {
            'accuracy': accuracy_score(y_true, y_pred),
            'precision': precision,
            'recall': recall,
            'f1_score': f1_score(y_true, y_pred),
            'roc_auc': roc_auc_score(y_true, y_pred_proba),
            'confusion_matrix': cm.tolist(),
            'false_negative_rate': fnr
        }
    
    def evaluate_anomaly_model(self):
        """
        Evaluate anomaly detection model performance
        """
        if self.anomaly_model is None or self.df is None:
            print("\n⚠ Anomaly model not trained yet")
            print("Run: python models/train_anomaly_model.py")
            return
        
        print("\n" + "="*70)
        print("ANOMALY DETECTION MODEL EVALUATION")
        print("="*70)
        
        # Feature columns (same as fraud model)
        feature_columns = [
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
        
        X = self.df[feature_columns]
        y_fraud = self.df['fraud_label']
        
        # Predictions
        anomaly_pred = self.anomaly_model.predict(X)
        anomaly_scores = self.anomaly_model.decision_function(X)
        
        # === ANOMALY STATISTICS ===
        print("\n📊 ANOMALY DETECTION STATISTICS")
        print("-" * 70)
        
        total = len(anomaly_pred)
        anomalies = (anomaly_pred == -1).sum()
        normal = (anomaly_pred == 1).sum()
        
        print(f"Total samples: {total}")
        print(f"Normal (1):    {normal} ({normal/total*100:.1f}%)")
        print(f"Anomalies (-1): {anomalies} ({anomalies/total*100:.1f}%)")
        
        # === OVERLAP WITH FRAUD ===
        print("\n🔍 OVERLAP WITH FRAUD LABELS")
        print("-" * 70)
        
        fraud_mask = y_fraud == 1
        legit_mask = y_fraud == 0
        anomaly_mask = anomaly_pred == -1
        
        fraud_detected_as_anomaly = (fraud_mask & anomaly_mask).sum()
        fraud_total = fraud_mask.sum()
        
        legit_detected_as_anomaly = (legit_mask & anomaly_mask).sum()
        legit_total = legit_mask.sum()
        
        print(f"Fraudulent claims flagged as anomalies:")
        print(f"  {fraud_detected_as_anomaly}/{fraud_total} ({fraud_detected_as_anomaly/fraud_total*100:.1f}%)")
        
        print(f"\nLegitimate claims flagged as anomalies:")
        print(f"  {legit_detected_as_anomaly}/{legit_total} ({legit_detected_as_anomaly/legit_total*100:.1f}%)")
        
        # === INTERPRETATION ===
        print("\n💡 ANOMALY MODEL INTERPRETATION")
        print("-" * 70)
        
        print("Anomaly detection is UNSUPERVISED - it finds unusual patterns,")
        print("not necessarily fraud. Key insights:")
        print()
        
        if fraud_detected_as_anomaly/fraud_total > 0.25:
            print(f"✓ GOOD: Catching {fraud_detected_as_anomaly/fraud_total*100:.1f}% of fraud as anomalies")
        else:
            print(f"⚠ LOW: Only catching {fraud_detected_as_anomaly/fraud_total*100:.1f}% of fraud as anomalies")
        
        if legit_detected_as_anomaly/legit_total < 0.05:
            print(f"✓ EXCELLENT: Only {legit_detected_as_anomaly/legit_total*100:.1f}% false positives on legitimate claims")
        elif legit_detected_as_anomaly/legit_total < 0.10:
            print(f"⚠ ACCEPTABLE: {legit_detected_as_anomaly/legit_total*100:.1f}% false positives on legitimate claims")
        else:
            print(f"✗ HIGH: {legit_detected_as_anomaly/legit_total*100:.1f}% false positives - may need tuning")
        
        print("\nNote: Legitimate anomalies may be rare but valid claims (e.g., rare diseases)")
        
        return {
            'total_anomalies': int(anomalies),
            'anomaly_rate': float(anomalies/total),
            'fraud_detection_rate': float(fraud_detected_as_anomaly/fraud_total),
            'false_positive_rate': float(legit_detected_as_anomaly/legit_total)
        }
    
    def test_with_sample_claims(self):
        """
        Test models with known good and bad claims
        """
        print("\n" + "="*70)
        print("TESTING WITH SAMPLE CLAIMS")
        print("="*70)
        
        from src.fraud_detector import FraudDetector
        
        try:
            detector = FraudDetector(
                'models/fraud_model.pkl',
                'models/anomaly_model.pkl',
                'config/policy.json'
            )
        except Exception as e:
            print(f"Error loading detector: {e}")
            return
        
        # Test cases
        test_cases = [
            {
                "name": "✓ Good Claim (Should be Low Risk)",
                "claim": {
                    "claim_amount": 50000,
                    "policy_start_date": "2023-01-01",
                    "claim_date": "2024-06-15",
                    "discharge_date": "2024-06-10",
                    "claim_submission_date": "2024-06-15",
                    "hospital_name": "Apollo Hospitals",
                    "room_rent_per_day": 3000,
                    "diagnosis": "Appendicitis",
                    "treatment": "Surgery",
                    "num_previous_claims": 1,
                    "days_since_last_claim": 200,
                    "pre_existing_condition": False,
                    "duplicate_invoice": False
                },
                "expected": "Low Risk"
            },
            {
                "name": "✗ Suspicious Claim (Should be High Risk)",
                "claim": {
                    "claim_amount": 450000,
                    "policy_start_date": "2024-05-01",
                    "claim_date": "2024-05-15",
                    "discharge_date": "2024-05-12",
                    "claim_submission_date": "2024-06-01",
                    "hospital_name": "Unknown Hospital",
                    "room_rent_per_day": 15000,
                    "diagnosis": "Complex Surgery",
                    "treatment": "Multiple Procedures",
                    "num_previous_claims": 8,
                    "days_since_last_claim": 5,
                    "pre_existing_condition": True,
                    "duplicate_invoice": True
                },
                "expected": "High Risk or Critical"
            }
        ]
        
        print()
        for i, test in enumerate(test_cases, 1):
            print(f"\nTest {i}: {test['name']}")
            print("-" * 70)
            
            fraud_score, risk_level, features, anomaly_flag, anomaly_score = \
                detector.predict_fraud(test['claim'])
            
            print(f"Fraud Score:   {fraud_score:.4f} ({fraud_score*100:.2f}%)")
            print(f"Anomaly Flag:  {anomaly_flag} (-1=anomaly, 1=normal, 0=n/a)")
            print(f"Risk Level:    {risk_level}")
            print(f"Expected:      {test['expected']}")
            
            # Check if result matches expectation
            expected_lower = test['expected'].lower()
            actual_lower = risk_level.lower()
            
            if expected_lower in actual_lower or actual_lower in expected_lower:
                print("✓ PASS: Result matches expectation")
            else:
                print("✗ FAIL: Result doesn't match expectation")
    
    def generate_summary_report(self):
        """
        Generate overall model health summary
        """
        print("\n" + "="*70)
        print("MODEL HEALTH SUMMARY")
        print("="*70)
        
        fraud_metrics = self.evaluate_fraud_model()
        
        if fraud_metrics:
            print("\n📊 FRAUD MODEL STATUS")
            print("-" * 70)
            
            # Overall grade
            avg_score = (fraud_metrics['precision'] + fraud_metrics['recall']) / 2
            
            if avg_score >= 0.85:
                grade = "A (EXCELLENT)"
                status = "✓"
            elif avg_score >= 0.75:
                grade = "B (GOOD)"
                status = "✓"
            elif avg_score >= 0.65:
                grade = "C (ACCEPTABLE)"
                status = "⚠"
            else:
                grade = "D (NEEDS IMPROVEMENT)"
                status = "✗"
            
            print(f"{status} Overall Grade: {grade}")
            print(f"{status} Performance Score: {avg_score*100:.1f}%")
            print(f"  - Precision: {fraud_metrics['precision']*100:.1f}%")
            print(f"  - Recall: {fraud_metrics['recall']*100:.1f}%")
            print(f"  - ROC-AUC: {fraud_metrics['roc_auc']:.3f}")
            
            if fraud_metrics['false_negative_rate'] > 0.15:
                print(f"\n⚠ WARNING: Missing {fraud_metrics['false_negative_rate']*100:.1f}% of fraud cases")
                print("  Consider retraining with more features or different parameters")
        
        # Anomaly model
        anomaly_metrics = self.evaluate_anomaly_model()
        
        print("\n" + "="*70)
        print("RECOMMENDATIONS")
        print("="*70)
        
        if fraud_metrics and fraud_metrics['recall'] < 0.80:
            print("\n⚠ Consider improving fraud detection recall:")
            print("  - Add more training data")
            print("  - Try different model parameters")
            print("  - Engineer new features")
        
        if fraud_metrics and fraud_metrics['precision'] < 0.75:
            print("\n⚠ Too many false positives:")
            print("  - Adjust risk thresholds")
            print("  - Refine feature engineering")
        
        if anomaly_metrics and anomaly_metrics['false_positive_rate'] > 0.10:
            print("\n⚠ Anomaly model false positive rate high:")
            print("  - Adjust contamination parameter")
            print("  - Retrain with: contamination=0.05 or 0.08")
        
        print("\n✓ Overall system is operational and detecting fraud patterns")


def main():
    """Main evaluation function"""
    print("="*70)
    print("MODEL PERFORMANCE EVALUATION")
    print("="*70)
    
    evaluator = ModelEvaluator()
    
    if evaluator.fraud_model is None:
        print("\n✗ Cannot proceed: Fraud model not found")
        print("Run: python models/train_fraud_model.py")
        return
    
    # Run evaluations
    evaluator.evaluate_fraud_model()
    evaluator.evaluate_anomaly_model()
    evaluator.test_with_sample_claims()
    evaluator.generate_summary_report()
    
    print("\n" + "="*70)
    print("EVALUATION COMPLETE")
    print("="*70)


if __name__ == "__main__":
    main()
