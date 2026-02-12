"""
Synthetic Fraud Dataset Generation for Health Insurance Claims
Generates realistic fraud patterns based on various risk indicators
"""

import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta

np.random.seed(42)

def generate_fraud_dataset(n_samples=5000):
    """
    Generate synthetic claims data with fraud indicators
    """
    
    data = []
    
    # Load policy for reference
    import os
    policy_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', 'policy.json')
    with open(policy_path, 'r') as f:
        policy = json.load(f)
    
    coverage_limit = policy['coverage_limit']
    network_hospitals = policy['network_hospitals']
    blacklisted_hospitals = policy['blacklisted_hospitals']
    waiting_period = policy['waiting_period_days']
    
    # Extended hospital list
    all_hospitals = network_hospitals + [
        "General Hospital", "City Hospital", "Metro Medical Center",
        "Community Health Center", "District Hospital"
    ] + blacklisted_hospitals
    
    # Treatment types
    treatments = [
        "Hospitalization", "Surgery", "ICU", "Daycare Procedures",
        "Cardiac Surgery", "Joint Replacement", "Cataract Surgery",
        "Dialysis", "Chemotherapy", "Emergency Care"
    ]
    
    for i in range(n_samples):
        # Basic claim attributes
        claim_amount = np.random.choice([
            np.random.uniform(10000, 100000),  # Normal claims (60%)
            np.random.uniform(100000, 300000),  # High claims (30%)
            np.random.uniform(300000, 600000)   # Very high claims (10%)
        ], p=[0.6, 0.3, 0.1])
        
        days_since_policy_start = np.random.randint(1, 1095)  # Up to 3 years
        num_previous_claims = np.random.poisson(1.5)  # Average 1.5 claims
        days_since_last_claim = np.random.randint(10, 365) if num_previous_claims > 0 else 365
        
        # Hospital selection with fraud probability
        hospital_type = np.random.choice(['network', 'non_network', 'blacklisted'], 
                                        p=[0.7, 0.25, 0.05])
        
        if hospital_type == 'network':
            hospital = np.random.choice(network_hospitals)
            blacklisted_hospital = 0
            non_network_hospital = 0
            hospital_risk_score = np.random.uniform(0.1, 0.3)
        elif hospital_type == 'blacklisted':
            hospital = np.random.choice(blacklisted_hospitals)
            blacklisted_hospital = 1
            non_network_hospital = 1
            hospital_risk_score = np.random.uniform(0.8, 1.0)
        else:
            hospital = "Non-Network Hospital"
            blacklisted_hospital = 0
            non_network_hospital = 1
            hospital_risk_score = np.random.uniform(0.3, 0.6)
        
        # Treatment selection
        treatment = np.random.choice(treatments)
        
        # Room rent check
        actual_room_rent = np.random.uniform(2000, 15000)
        room_rent_limit = policy['room_rent_limit_per_day']
        room_rent_exceeded = 1 if actual_room_rent > room_rent_limit else 0
        
        # Diagnosis-treatment mismatch
        diagnosis_treatment_mismatch = np.random.choice([0, 1], p=[0.85, 0.15])
        
        # Duplicate invoice flag
        duplicate_invoice_flag = np.random.choice([0, 1], p=[0.92, 0.08])
        
        # Waiting period violation
        waiting_period_violation = 1 if days_since_policy_start < waiting_period else 0
        
        # Pre-existing condition claim
        pre_existing_claim = np.random.choice([0, 1], p=[0.85, 0.15])
        if pre_existing_claim and days_since_policy_start < policy['pre_existing_waiting_period_days']:
            waiting_period_violation = 1
        
        # Late submission
        days_to_submission = np.random.randint(1, 60)
        late_submission_flag = 1 if days_to_submission > policy['claim_submission_days_limit'] else 0
        
        # Calculate derived features
        claim_amount_ratio = claim_amount / coverage_limit
        
        # Suspicious rapid claims
        rapid_claim_flag = 1 if days_since_last_claim < 30 and num_previous_claims > 0 else 0
        
        # High frequency claimant
        claim_frequency_risk = min(num_previous_claims / 5.0, 1.0)  # Normalize
        
        # === FRAUD LABEL LOGIC ===
        fraud_score = 0.0
        
        # Strong fraud indicators (high weight)
        if blacklisted_hospital:
            fraud_score += 0.5
        
        if claim_amount_ratio > 1.0:  # Claim exceeds coverage
            fraud_score += 0.4
        
        if duplicate_invoice_flag:
            fraud_score += 0.3
        
        if waiting_period_violation:
            fraud_score += 0.25
        
        # Medium fraud indicators
        if diagnosis_treatment_mismatch:
            fraud_score += 0.2
        
        if late_submission_flag:
            fraud_score += 0.15
        
        if rapid_claim_flag:
            fraud_score += 0.15
        
        # Mild fraud indicators
        if room_rent_exceeded:
            fraud_score += 0.1
        
        if non_network_hospital and not blacklisted_hospital:
            fraud_score += 0.1
        
        # Hospital risk contribution
        fraud_score += hospital_risk_score * 0.2
        
        # Claim frequency risk
        fraud_score += claim_frequency_risk * 0.1
        
        # Normalize fraud score to 0-1
        fraud_score = min(fraud_score, 1.0)
        
        # Determine fraud label based on fraud score
        # Add some noise to make it realistic
        noise = np.random.uniform(-0.1, 0.1)
        final_fraud_score = max(0, min(1, fraud_score + noise))
        
        fraud_label = 1 if final_fraud_score > 0.5 else 0
        
        # Build record
        record = {
            'claim_id': f'CLM-{i+1:06d}',
            'claim_amount': round(claim_amount, 2),
            'coverage_limit': coverage_limit,
            'claim_amount_ratio': round(claim_amount_ratio, 4),
            'days_since_policy_start': days_since_policy_start,
            'waiting_period_violation': waiting_period_violation,
            'num_previous_claims': num_previous_claims,
            'days_since_last_claim': days_since_last_claim,
            'blacklisted_hospital': blacklisted_hospital,
            'non_network_hospital': non_network_hospital,
            'room_rent_exceeded': room_rent_exceeded,
            'diagnosis_treatment_mismatch': diagnosis_treatment_mismatch,
            'duplicate_invoice_flag': duplicate_invoice_flag,
            'late_submission_flag': late_submission_flag,
            'hospital_risk_score': round(hospital_risk_score, 4),
            'rapid_claim_flag': rapid_claim_flag,
            'claim_frequency_risk': round(claim_frequency_risk, 4),
            'fraud_label': fraud_label,
            'fraud_score_actual': round(final_fraud_score, 4)  # For validation
        }
        
        data.append(record)
    
    df = pd.DataFrame(data)
    
    print(f"Dataset generated: {len(df)} samples")
    print(f"Fraud cases: {df['fraud_label'].sum()} ({df['fraud_label'].mean()*100:.2f}%)")
    print(f"Legitimate cases: {(1-df['fraud_label']).sum()} ({(1-df['fraud_label']).mean()*100:.2f}%)")
    
    return df


if __name__ == "__main__":
    # Generate dataset
    df = generate_fraud_dataset(5000)
    
    # Save to CSV
    import os
    output_path = os.path.join(os.path.dirname(__file__), 'fraud_dataset.csv')
    df.to_csv(output_path, index=False)
    print(f"\n✓ Dataset saved to {output_path}")
    
    # Display summary statistics
    print("\n" + "="*60)
    print("DATASET SUMMARY")
    print("="*60)
    print(df.describe())
    
    print("\n" + "="*60)
    print("FRAUD DISTRIBUTION")
    print("="*60)
    print(df['fraud_label'].value_counts())
    
    print("\n" + "="*60)
    print("FEATURE CORRELATION WITH FRAUD")
    print("="*60)
    correlations = df.corr()['fraud_label'].sort_values(ascending=False)
    print(correlations)
