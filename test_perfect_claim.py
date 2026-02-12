"""
Test Perfect Claim PDF with OCR Endpoint
Quick script to test the PDF without using Swagger
"""

import requests
import json

def test_pdf_claim():
    """Test the perfect_working_claim.pdf with OCR endpoint"""
    
    print("="*70)
    print("TESTING PERFECT CLAIM PDF")
    print("="*70)
    
    # API endpoint
    url = "http://localhost:8000/submit-claim-ocr"
    
    # Check if server is running
    try:
        health_check = requests.get("http://localhost:8000/health", timeout=2)
        print("\n✓ Server is running")
    except requests.exceptions.RequestException:
        print("\n✗ Server is NOT running!")
        print("\nPlease start the server first:")
        print("  python app.py")
        return
    
    # Prepare the PDF file
    pdf_file = "perfect_working_claim.pdf"
    
    print(f"\nUploading: {pdf_file}")
    print("Please wait... (OCR extraction takes 30-40 seconds first time)")
    
    try:
        # Open and send the PDF
        with open(pdf_file, 'rb') as f:
            files = {
                'claim_file': (pdf_file, f, 'application/pdf')
            }
            data = {
                'policy_id': '',  # Optional
                'ocr_method': 'trocr'
            }
            
            print("\nSending request...")
            response = requests.post(url, files=files, data=data, timeout=120)
        
        print(f"\n{'='*70}")
        print(f"RESPONSE STATUS: {response.status_code}")
        print(f"{'='*70}")
        
        if response.status_code == 200:
            result = response.json()
            
            # Display key results
            print(f"\n✅ SUCCESS!")
            print(f"\n{'='*70}")
            print("CLAIM DECISION")
            print(f"{'='*70}")
            print(f"Decision: {result.get('decision', 'N/A')}")
            print(f"Risk Level: {result.get('risk_level', 'N/A')}")
            print(f"Fraud Score: {result.get('fraud_score', 0)*100:.1f}%")
            print(f"Payable Amount: Rs {result.get('payable_amount', 0):,.0f}")
            
            # OCR Extraction Details
            if 'ocr_metadata' in result:
                ocr = result['ocr_metadata']
                print(f"\n{'='*70}")
                print("OCR EXTRACTION")
                print(f"{'='*70}")
                print(f"Text Extracted: {ocr.get('text_length', 0)} characters")
                print(f"Validation: {'✓ PASS' if ocr.get('validation_passed') else '✗ FAIL'}")
                if ocr.get('missing_fields'):
                    print(f"Missing Fields: {', '.join(ocr['missing_fields'])}")
            
            # Extracted Claim Data
            if 'extracted_claim' in result:
                claim = result['extracted_claim']
                print(f"\n{'='*70}")
                print("EXTRACTED FIELDS")
                print(f"{'='*70}")
                print(f"Patient Name: {claim.get('patient_name', 'N/A')}")
                print(f"Hospital: {claim.get('hospital_name', 'N/A')}")
                print(f"Diagnosis: {claim.get('diagnosis', 'N/A')}")
                print(f"Treatment: {claim.get('treatment', 'N/A')}")
                print(f"Claim Amount: Rs {claim.get('claim_amount', 0):,.0f}")
                print(f"Room Rent/Day: Rs {claim.get('room_rent_per_day', 0):,.0f}")
                print(f"Admission: {claim.get('admission_date', 'N/A')}")
                print(f"Discharge: {claim.get('discharge_date', 'N/A')}")
                print(f"Doctor: {claim.get('doctor_name', 'N/A')}")
            
            # Payment Breakdown
            if result.get('payment_breakdown'):
                breakdown = result['payment_breakdown']
                print(f"\n{'='*70}")
                print("PAYMENT BREAKDOWN")
                print(f"{'='*70}")
                for key, value in breakdown.items():
                    if isinstance(value, (int, float)):
                        print(f"{key}: Rs {value:,.2f}")
                    else:
                        print(f"{key}: {value}")
            
            # Coverage Issues
            if result.get('coverage_issues'):
                print(f"\n{'='*70}")
                print("COVERAGE ISSUES")
                print(f"{'='*70}")
                for issue in result['coverage_issues']:
                    print(f"⚠️  {issue}")
            
            # Save full response
            with open('test_result.json', 'w') as f:
                json.dump(result, f, indent=2)
            print(f"\n✓ Full response saved to: test_result.json")
            
        else:
            print(f"\n❌ ERROR!")
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.text}")
    
    except FileNotFoundError:
        print(f"\n✗ File not found: {pdf_file}")
        print("\nPlease run first:")
        print("  python create_perfect_working_claim.py")
    
    except requests.exceptions.Timeout:
        print("\n✗ Request timed out!")
        print("OCR processing takes time. Try increasing timeout or check server logs.")
    
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()

def test_json_claim():
    """Test with JSON format (faster, no OCR)"""
    
    print("\n" + "="*70)
    print("TESTING WITH JSON (No OCR)")
    print("="*70)
    
    url = "http://localhost:8000/submit-claim"
    
    claim_data = {
        "claim_id": "CLM-2024-12345",
        "claim_amount": 85000,
        "policy_start_date": "2024-01-01",
        "claim_date": "2024-06-15",
        "discharge_date": "2024-06-05",
        "claim_submission_date": "2024-06-20",
        "hospital_name": "Apollo Hospitals",
        "room_rent_per_day": 4000,
        "diagnosis": "Acute Appendicitis",
        "treatment": "Appendectomy Surgery",
        "num_previous_claims": 0,
        "days_since_last_claim": 365,
        "pre_existing_condition": False,
        "duplicate_invoice": False,
        "is_accident": False
    }
    
    try:
        print("\nSending JSON request...")
        response = requests.post(url, json=claim_data, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✅ SUCCESS!")
            print(f"Decision: {result.get('decision')}")
            print(f"Payable: Rs {result.get('payable_amount', 0):,.0f}")
            print(f"Risk: {result.get('risk_level')}")
        else:
            print(f"\n❌ ERROR: {response.status_code}")
            print(response.text)
    
    except Exception as e:
        print(f"\n✗ Error: {e}")

if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════════════════════╗
║                                                                    ║
║              OCR CLAIM SUBMISSION TEST                             ║
║                                                                    ║
╚════════════════════════════════════════════════════════════════════╝
""")
    
    print("Choose test method:")
    print("1. Test PDF with OCR (slower, ~40 seconds)")
    print("2. Test JSON without OCR (fast, ~2 seconds)")
    
    choice = input("\nEnter choice (1 or 2): ").strip()
    
    if choice == "1":
        test_pdf_claim()
    elif choice == "2":
        test_json_claim()
    else:
        print("\nInvalid choice. Running both tests...")
        test_json_claim()
        print("\n")
        test_pdf_claim()
