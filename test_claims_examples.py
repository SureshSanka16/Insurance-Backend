"""
Test Claims Examples
Sample claims to test the enhanced fraud + anomaly detection system
"""

# ============================================================
# SCENARIO 1: LOW RISK - Normal Legitimate Claim
# ============================================================

low_risk_claim = {
    "claim_id": "CLM-LOW-001",
    "claim_amount": 45000,
    "policy_start_date": "2023-01-01",
    "claim_date": "2024-06-15",
    "discharge_date": "2024-06-10",
    "claim_submission_date": "2024-06-15",
    "hospital_name": "Apollo Hospitals",
    "room_rent_per_day": 3000,
    "diagnosis": "Acute Appendicitis",
    "treatment": "Appendectomy Surgery",
    "num_previous_claims": 1,
    "days_since_last_claim": 180,
    "pre_existing_condition": False,
    "duplicate_invoice": False,
    "is_accident": False
}

# ============================================================
# SCENARIO 2: MEDIUM RISK - Moderate Fraud Indicators
# ============================================================

medium_risk_claim = {
    "claim_id": "CLM-MEDIUM-001",
    "claim_amount": 120000,
    "policy_start_date": "2023-06-01",
    "claim_date": "2024-06-15",
    "discharge_date": "2024-06-10",
    "claim_submission_date": "2024-06-25",  # Late submission
    "hospital_name": "City Hospital",  # Non-network
    "room_rent_per_day": 6000,  # High room rent
    "diagnosis": "Cardiac Issue",
    "treatment": "Cardiac Surgery",
    "num_previous_claims": 3,
    "days_since_last_claim": 60,
    "pre_existing_condition": False,
    "duplicate_invoice": False,
    "is_accident": False
}

# ============================================================
# SCENARIO 3: HIGH RISK - Strong Fraud Indicators
# ============================================================

high_risk_claim = {
    "claim_id": "CLM-HIGH-001",
    "claim_amount": 350000,
    "policy_start_date": "2024-01-01",
    "claim_date": "2024-02-01",  # Only 30 days after policy start
    "discharge_date": "2024-01-28",
    "claim_submission_date": "2024-02-15",  # Late
    "hospital_name": "Suspicious Clinic",  # Non-network
    "room_rent_per_day": 12000,  # Excessive room rent
    "diagnosis": "Complex Surgery",
    "treatment": "Multiple Procedures",
    "num_previous_claims": 5,
    "days_since_last_claim": 15,  # Rapid claims
    "pre_existing_condition": True,
    "duplicate_invoice": True,  # Red flag
    "is_accident": False
}

# ============================================================
# SCENARIO 4: ANOMALOUS PATTERN - Unusual but Possibly Legitimate
# ============================================================

anomalous_claim = {
    "claim_id": "CLM-ANOMALY-001",
    "claim_amount": 280000,  # Very high amount
    "policy_start_date": "2020-01-01",  # Old policy
    "claim_date": "2024-06-15",
    "discharge_date": "2024-06-10",
    "claim_submission_date": "2024-06-16",
    "hospital_name": "Specialty Hospital",
    "room_rent_per_day": 9000,  # High but for specialty care
    "diagnosis": "Rare Disease",
    "treatment": "Specialized Transplant Procedure",
    "num_previous_claims": 0,  # First claim in 4 years - unusual
    "days_since_last_claim": 1460,  # 4 years
    "pre_existing_condition": False,
    "duplicate_invoice": False,
    "is_accident": False
}

# ============================================================
# SCENARIO 5: CRITICAL - High Fraud + Anomaly
# ============================================================

critical_claim = {
    "claim_id": "CLM-CRITICAL-001",
    "claim_amount": 475000,  # Extremely high
    "policy_start_date": "2024-05-01",
    "claim_date": "2024-05-10",  # Only 9 days after policy start
    "discharge_date": "2024-05-08",
    "claim_submission_date": "2024-06-01",  # Very late
    "hospital_name": "Unknown Hospital",  # Suspicious
    "room_rent_per_day": 15000,  # Excessive
    "diagnosis": "Multiple Conditions",
    "treatment": "Complex Multi-Organ Surgery",
    "num_previous_claims": 7,  # Too many
    "days_since_last_claim": 5,  # Very rapid
    "pre_existing_condition": True,
    "duplicate_invoice": True,
    "is_accident": False
}

# ============================================================
# SCENARIO 6: REJECTED - Coverage Violation
# ============================================================

rejected_claim = {
    "claim_id": "CLM-REJECTED-001",
    "claim_amount": 550000,  # Exceeds coverage limit (500k)
    "policy_start_date": "2024-06-01",
    "claim_date": "2024-06-05",  # Within waiting period
    "discharge_date": "2024-06-03",
    "claim_submission_date": "2024-06-06",
    "hospital_name": "Apollo Hospitals",
    "room_rent_per_day": 4000,
    "diagnosis": "Emergency Surgery",
    "treatment": "Complex Procedure",
    "num_previous_claims": 0,
    "days_since_last_claim": 365,
    "pre_existing_condition": True,  # Within pre-existing waiting period
    "duplicate_invoice": False,
    "is_accident": False
}

# ============================================================
# SCENARIO 7: ACCIDENT CLAIM - Different Risk Profile
# ============================================================

accident_claim = {
    "claim_id": "CLM-ACCIDENT-001",
    "claim_amount": 95000,
    "policy_start_date": "2023-03-01",
    "claim_date": "2024-06-15",
    "discharge_date": "2024-06-12",
    "claim_submission_date": "2024-06-18",
    "hospital_name": "Max HealthCare",
    "room_rent_per_day": 4500,
    "diagnosis": "Fracture - Multiple Bones",
    "treatment": "Orthopedic Surgery",
    "num_previous_claims": 1,
    "days_since_last_claim": 200,
    "pre_existing_condition": False,
    "duplicate_invoice": False,
    "is_accident": True  # Accident claims may have different patterns
}

# ============================================================
# SCENARIO 8: RAPID CLAIMS - Frequent Claimant
# ============================================================

rapid_claims_pattern = {
    "claim_id": "CLM-RAPID-001",
    "claim_amount": 65000,
    "policy_start_date": "2022-01-01",
    "claim_date": "2024-06-15",
    "discharge_date": "2024-06-10",
    "claim_submission_date": "2024-06-16",
    "hospital_name": "Fortis Healthcare",
    "room_rent_per_day": 3500,
    "diagnosis": "Minor Surgery",
    "treatment": "Day Care Procedure",
    "num_previous_claims": 8,  # Many claims
    "days_since_last_claim": 20,  # Very recent
    "pre_existing_condition": False,
    "duplicate_invoice": False,
    "is_accident": False
}


# ============================================================
# ALL TEST CLAIMS LIST
# ============================================================

all_test_claims = [
    low_risk_claim,
    medium_risk_claim,
    high_risk_claim,
    anomalous_claim,
    critical_claim,
    rejected_claim,
    accident_claim,
    rapid_claims_pattern
]


# ============================================================
# TESTING FUNCTIONS
# ============================================================

def test_with_api(claim, base_url="http://localhost:8000"):
    """
    Test a claim using the API endpoint
    """
    import requests
    import json
    
    try:
        response = requests.post(
            f"{base_url}/submit-claim",
            json=claim,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n{'='*60}")
            print(f"Claim ID: {result['claim_id']}")
            print(f"{'='*60}")
            print(f"Decision: {result['decision']}")
            print(f"Payable Amount: ₹{result['payable_amount']:,.2f}")
            print(f"Fraud Score: {result['fraud_score']:.4f}")
            print(f"Anomaly Flag: {result.get('anomaly_flag', 0)} (-1=anomaly, 1=normal)")
            print(f"Anomaly Score: {result.get('anomaly_score', 0.0):.4f}")
            print(f"Risk Level: {result['risk_level']}")
            
            if result.get('fraud_indicators'):
                print(f"\n⚠ Risk Indicators:")
                for indicator in result['fraud_indicators']:
                    print(f"  • {indicator}")
            
            if result.get('coverage_issues'):
                print(f"\n✗ Coverage Issues:")
                for issue in result['coverage_issues']:
                    print(f"  • {issue}")
            
            return result
        else:
            print(f"Error: {response.status_code}")
            print(response.text)
            return None
            
    except Exception as e:
        print(f"Error testing claim: {e}")
        return None


def test_with_agent(claim):
    """
    Test a claim directly with the agent
    """
    from src.agent import ClaimsAgent
    
    try:
        agent = ClaimsAgent()
        result = agent.process_claim(claim)
        
        print(f"\n{'='*60}")
        print(f"Claim ID: {result['claim_id']}")
        print(f"{'='*60}")
        print(f"Decision: {result['decision']}")
        print(f"Payable Amount: ₹{result['payable_amount']:,.2f}")
        print(f"Fraud Score: {result['fraud_score']:.4f}")
        print(f"Anomaly Flag: {result.get('anomaly_flag', 0)} (-1=anomaly, 1=normal)")
        print(f"Anomaly Score: {result.get('anomaly_score', 0.0):.4f}")
        print(f"Risk Level: {result['risk_level']}")
        
        if result.get('fraud_indicators'):
            print(f"\n⚠ Risk Indicators:")
            for indicator in result['fraud_indicators']:
                print(f"  • {indicator}")
        
        if result.get('coverage_issues'):
            print(f"\n✗ Coverage Issues:")
            for issue in result['coverage_issues']:
                print(f"  • {issue}")
        
        print(f"\nExplanation:")
        print(result['explanation'])
        
        return result
        
    except Exception as e:
        print(f"Error: {e}")
        return None


def test_all_claims_with_agent():
    """
    Test all sample claims using the agent
    """
    print("\n" + "="*60)
    print("TESTING ALL SAMPLE CLAIMS")
    print("="*60)
    
    results = []
    for claim in all_test_claims:
        result = test_with_agent(claim)
        results.append(result)
        input("\nPress Enter to continue to next claim...")
    
    return results


def test_all_claims_with_api():
    """
    Test all sample claims using the API
    """
    print("\n" + "="*60)
    print("TESTING ALL SAMPLE CLAIMS VIA API")
    print("="*60)
    
    results = []
    for claim in all_test_claims:
        result = test_with_api(claim)
        results.append(result)
        print("\n" + "-"*60)
    
    return results


# ============================================================
# CURL COMMANDS FOR API TESTING
# ============================================================

def generate_curl_commands():
    """
    Generate curl commands for testing via command line
    """
    import json
    
    print("\n" + "="*60)
    print("CURL COMMANDS FOR API TESTING")
    print("="*60)
    
    for i, claim in enumerate(all_test_claims, 1):
        print(f"\n# Test Claim {i}: {claim['claim_id']}")
        print(f"curl -X POST \"http://localhost:8000/submit-claim\" \\")
        print(f"  -H \"Content-Type: application/json\" \\")
        print(f"  -d '{json.dumps(claim, indent=2)}'")
        print()


# ============================================================
# MAIN - Interactive Testing
# ============================================================

if __name__ == "__main__":
    import sys
    
    print("\n" + "="*60)
    print("CLAIMS TESTING UTILITY")
    print("="*60)
    print("\nAvailable test scenarios:")
    print("1. Low Risk - Normal legitimate claim")
    print("2. Medium Risk - Moderate fraud indicators")
    print("3. High Risk - Strong fraud indicators")
    print("4. Anomalous Pattern - Unusual but possibly legitimate")
    print("5. Critical - High fraud + anomaly")
    print("6. Rejected - Coverage violation")
    print("7. Accident Claim")
    print("8. Rapid Claims Pattern")
    print("9. Test ALL claims with Agent")
    print("10. Test ALL claims with API")
    print("11. Generate curl commands")
    print("0. Exit")
    
    while True:
        try:
            choice = input("\nSelect a test scenario (0-11): ").strip()
            
            if choice == "0":
                print("Exiting...")
                break
            
            elif choice == "1":
                test_with_agent(low_risk_claim)
            
            elif choice == "2":
                test_with_agent(medium_risk_claim)
            
            elif choice == "3":
                test_with_agent(high_risk_claim)
            
            elif choice == "4":
                test_with_agent(anomalous_claim)
            
            elif choice == "5":
                test_with_agent(critical_claim)
            
            elif choice == "6":
                test_with_agent(rejected_claim)
            
            elif choice == "7":
                test_with_agent(accident_claim)
            
            elif choice == "8":
                test_with_agent(rapid_claims_pattern)
            
            elif choice == "9":
                test_all_claims_with_agent()
            
            elif choice == "10":
                test_all_claims_with_api()
            
            elif choice == "11":
                generate_curl_commands()
            
            else:
                print("Invalid choice. Please select 0-11.")
        
        except KeyboardInterrupt:
            print("\n\nExiting...")
            break
        except Exception as e:
            print(f"\nError: {e}")
