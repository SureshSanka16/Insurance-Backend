# Test Script for Claims Agent

import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("\n" + "="*60)
    print("Testing Health Endpoint")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))


def test_claim(claim_file):
    """Test claim submission"""
    print("\n" + "="*60)
    print(f"Testing Claim: {claim_file}")
    print("="*60)
    
    with open(f"sample_claims/{claim_file}", 'r') as f:
        claim_data = json.load(f)
    
    print(f"\nSubmitting claim: {claim_data['claim_id']}")
    print(f"Amount: ₹{claim_data['claim_amount']:,.0f}")
    print(f"Hospital: {claim_data['hospital_name']}")
    
    response = requests.post(f"{BASE_URL}/submit-claim", json=claim_data)
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n{'='*60}")
        print("RESULT")
        print(f"{'='*60}")
        print(f"Decision: {result['decision']}")
        print(f"Payable Amount: ₹{result['payable_amount']:,.2f}")
        print(f"Fraud Score: {result['fraud_score']:.4f}")
        print(f"Risk Level: {result['risk_level']}")
        
        if result['fraud_indicators']:
            print(f"\nFraud Indicators:")
            for indicator in result['fraud_indicators']:
                print(f"  ⚠ {indicator}")
        
        if result['coverage_issues']:
            print(f"\nCoverage Issues:")
            for issue in result['coverage_issues']:
                print(f"  ✗ {issue}")
        
        print(f"\nExplanation:")
        print(result['explanation'][:300] + "...")
    else:
        print(f"Error: {response.status_code}")
        print(response.text)


def main():
    print("="*60)
    print("Health Insurance Claims Agent - Test Suite")
    print("="*60)
    print("\nMake sure the API server is running (python app.py)")
    input("Press Enter to start tests...")
    
    # Test health
    try:
        test_health()
    except Exception as e:
        print(f"\n✗ Health check failed: {e}")
        print("\nIs the server running? Start it with: python app.py")
        return
    
    # Test legitimate claim
    try:
        test_claim("legitimate_claim.json")
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
    
    # Test fraudulent claim
    try:
        test_claim("fraudulent_claim.json")
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
    
    # Test rejected claim
    try:
        test_claim("rejected_claim.json")
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
    
    print("\n" + "="*60)
    print("Testing Complete!")
    print("="*60)


if __name__ == "__main__":
    main()
