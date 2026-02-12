"""
Example Usage: OCR Claims Processing
Demonstrates how to use the OCR pipeline programmatically
"""

import json
from pathlib import Path


def example_1_ocr_extraction():
    """Example 1: Extract text from claim image"""
    print("="*70)
    print("EXAMPLE 1: OCR TEXT EXTRACTION")
    print("="*70)
    
    from ocr.trocr_extractor import TrOCRExtractor
    
    # Initialize extractor
    extractor = TrOCRExtractor()
    
    # Extract text from image
    image_path = "data/test_images/claim_form.jpg"
    
    if not Path(image_path).exists():
        print(f"\n⚠ Image not found: {image_path}")
        print("Place a test claim image at this path")
        return
    
    print(f"\nExtracting text from: {image_path}")
    text = extractor.extract_text_from_image(image_path)
    
    print(f"\nExtracted Text ({len(text)} characters):")
    print("-"*70)
    print(text)
    print("-"*70)


def example_2_text_parsing():
    """Example 2: Parse OCR text to structured claim"""
    print("\n" + "="*70)
    print("EXAMPLE 2: TEXT PARSING")
    print("="*70)
    
    from ocr.text_parser import ClaimTextParser
    
    # Sample OCR text
    sample_text = """
    HEALTH INSURANCE CLAIM FORM
    
    Claim ID: CLM-2024-001
    Policy Number: IL-778-21
    
    Patient Information:
    Name: Rajesh Kumar
    
    Hospital Details:
    Hospital: Apollo Hospitals, Mumbai
    Doctor: Dr. Sharma
    
    Admission Date: 15/01/2024
    Discharge Date: 20/01/2024
    
    Medical Information:
    Diagnosis: Acute Appendicitis
    Treatment: Appendectomy Surgery
    
    Financial Details:
    Room Charges: Rs. 8,000 per day
    Total Amount: Rs. 85,000
    """
    
    # Parse text
    parser = ClaimTextParser()
    claim_json = parser.parse_text_to_claim(sample_text)
    
    print("\nParsed Claim JSON:")
    print("-"*70)
    print(json.dumps(claim_json, indent=2))
    print("-"*70)
    
    # Validate
    is_valid, missing = parser.validate_extracted_claim(claim_json)
    print(f"\nValidation: {'✓ PASS' if is_valid else '✗ FAIL'}")
    if missing:
        print(f"Missing fields: {', '.join(missing)}")


def example_3_complete_pipeline():
    """Example 3: Complete OCR to decision pipeline"""
    print("\n" + "="*70)
    print("EXAMPLE 3: COMPLETE PIPELINE (OCR → Decision)")
    print("="*70)
    
    from ocr.claim_processor import OCRClaimProcessor
    
    # Initialize processor
    processor = OCRClaimProcessor()
    
    # Process claim from image
    image_path = "data/test_images/claim_form.jpg"
    
    if not Path(image_path).exists():
        print(f"\n⚠ Image not found: {image_path}")
        return
    
    print(f"\nProcessing claim from: {image_path}")
    
    result = processor.process_claim_from_images(
        claim_image_path=image_path,
        policy_id="IL-778-21"
    )
    
    # Display summary
    print("\n" + processor.get_processing_summary(result))


def example_4_api_submission():
    """Example 4: Submit claim via API"""
    print("\n" + "="*70)
    print("EXAMPLE 4: API SUBMISSION")
    print("="*70)
    
    import requests
    
    api_url = "http://localhost:8000/submit-claim-ocr"
    
    # Check if API is running
    try:
        health = requests.get("http://localhost:8000/health", timeout=2)
        if health.status_code != 200:
            print("\n⚠ API not running")
            print("Start with: python app.py")
            return
    except:
        print("\n⚠ Cannot connect to API")
        print("Start with: python app.py")
        return
    
    print("\n✓ API is running")
    
    # Prepare image
    image_path = "data/test_images/claim_form.jpg"
    
    if not Path(image_path).exists():
        print(f"\n⚠ Image not found: {image_path}")
        return
    
    # Submit claim
    print(f"\nUploading: {image_path}")
    
    with open(image_path, 'rb') as f:
        files = {
            'claim_image': ('claim.jpg', f, 'image/jpeg')
        }
        data = {
            'policy_id': 'IL-778-21',
            'ocr_method': 'trocr'
        }
        
        response = requests.post(api_url, files=files, data=data, timeout=60)
    
    if response.status_code == 200:
        result = response.json()
        
        print("\n✓ API Response:")
        print("-"*70)
        print(f"Claim ID: {result.get('claim_id')}")
        print(f"Decision: {result.get('decision')}")
        print(f"Payable Amount: ₹{result.get('payable_amount'):,.2f}")
        print(f"Fraud Score: {result.get('fraud_score'):.4f}")
        print(f"Risk Level: {result.get('risk_level')}")
        
        if result.get('ocr_metadata'):
            meta = result['ocr_metadata']
            print(f"\nOCR Quality:")
            print(f"  Text Length: {meta.get('text_length')} chars")
            print(f"  Validation: {'✓ PASS' if meta.get('validation_passed') else '✗ FAIL'}")
            if meta.get('missing_fields'):
                print(f"  Missing: {', '.join(meta['missing_fields'])}")
        
        print("-"*70)
    else:
        print(f"\n✗ API Error {response.status_code}")
        print(response.text)


def example_5_batch_processing():
    """Example 5: Batch process multiple claims"""
    print("\n" + "="*70)
    print("EXAMPLE 5: BATCH PROCESSING")
    print("="*70)
    
    from ocr.claim_processor import OCRClaimProcessor
    
    # Initialize processor
    processor = OCRClaimProcessor()
    
    # Find all test images
    test_dir = Path("data/test_images")
    
    if not test_dir.exists():
        print(f"\n⚠ Test images directory not found")
        return
    
    image_files = list(test_dir.glob("*.jpg")) + list(test_dir.glob("*.png"))
    
    if not image_files:
        print(f"\n⚠ No images found in {test_dir}")
        return
    
    print(f"\nFound {len(image_files)} images to process")
    
    # Process batch
    results = processor.batch_process_claims(
        claim_images=[str(img) for img in image_files[:3]],  # First 3
        policy_ids=["IL-778-21"] * 3
    )
    
    # Summary
    print("\n" + "="*70)
    print("BATCH PROCESSING SUMMARY")
    print("="*70)
    
    for i, result in enumerate(results, 1):
        if 'error' in result:
            print(f"\n{i}. ✗ Error: {result['error']}")
        else:
            print(f"\n{i}. ✓ {result.get('claim_id', 'N/A')}")
            print(f"   Decision: {result.get('decision')}")
            print(f"   Payable: ₹{result.get('payable_amount', 0):,.2f}")
            print(f"   Risk: {result.get('risk_level', 'Unknown')}")


def example_6_custom_parser():
    """Example 6: Customize text parser with custom patterns"""
    print("\n" + "="*70)
    print("EXAMPLE 6: CUSTOM PARSER PATTERNS")
    print("="*70)
    
    from ocr.text_parser import ClaimTextParser
    
    # Create parser
    parser = ClaimTextParser()
    
    # Add custom patterns
    print("\nAdding custom patterns:")
    parser.patterns['patient_age'] = r'Age:\s*(\d+)'
    parser.patterns['blood_group'] = r'Blood Group:\s*([A-Z]+[+-]?)'
    parser.patterns['emergency'] = r'Emergency:\s*(Yes|No)'
    
    print("  ✓ patient_age")
    print("  ✓ blood_group")
    print("  ✓ emergency")
    
    # Sample text with custom fields
    sample_text = """
    CLAIM FORM
    
    Policy: IL-778-21
    Patient: John Doe
    Age: 45
    Blood Group: O+
    
    Hospital: Apollo Hospitals
    Emergency: Yes
    
    Diagnosis: Heart Attack
    Amount: Rs. 150,000
    """
    
    # Parse
    claim = parser.parse_text_to_claim(sample_text)
    
    print("\nExtracted Data:")
    print("-"*70)
    print(json.dumps(claim, indent=2))
    print("-"*70)


def example_7_error_handling():
    """Example 7: Proper error handling"""
    print("\n" + "="*70)
    print("EXAMPLE 7: ERROR HANDLING")
    print("="*70)
    
    from ocr.claim_processor import OCRClaimProcessor
    
    processor = OCRClaimProcessor()
    
    # Test with non-existent image
    fake_image = "data/test_images/nonexistent.jpg"
    
    print(f"\nAttempting to process: {fake_image}")
    
    try:
        result = processor.process_claim_from_images(fake_image)
        
        if 'error' in result:
            print(f"\n✓ Error handled gracefully:")
            print(f"  {result['error']}")
        else:
            print("\n✓ Processing successful")
            
    except Exception as e:
        print(f"\n⚠ Exception caught: {e}")
        print("Remember to check file exists before processing")


def run_interactive_menu():
    """Interactive menu to run examples"""
    while True:
        print("\n" + "="*70)
        print("OCR CLAIMS PROCESSING - USAGE EXAMPLES")
        print("="*70)
        print("\n1. OCR Text Extraction")
        print("2. Text Parsing to JSON")
        print("3. Complete Pipeline (OCR → Decision)")
        print("4. API Submission")
        print("5. Batch Processing")
        print("6. Custom Parser Patterns")
        print("7. Error Handling")
        print("8. Run All Examples")
        print("0. Exit")
        
        choice = input("\nSelect example (0-8): ").strip()
        
        if choice == "0":
            print("\nExiting...")
            break
        elif choice == "1":
            example_1_ocr_extraction()
        elif choice == "2":
            example_2_text_parsing()
        elif choice == "3":
            example_3_complete_pipeline()
        elif choice == "4":
            example_4_api_submission()
        elif choice == "5":
            example_5_batch_processing()
        elif choice == "6":
            example_6_custom_parser()
        elif choice == "7":
            example_7_error_handling()
        elif choice == "8":
            print("\nRunning all examples...\n")
            example_1_ocr_extraction()
            example_2_text_parsing()
            example_3_complete_pipeline()
            example_4_api_submission()
            example_5_batch_processing()
            example_6_custom_parser()
            example_7_error_handling()
        else:
            print("\n⚠ Invalid choice")
        
        input("\nPress Enter to continue...")


if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════════════════════╗
║                                                                    ║
║      OCR CLAIMS PROCESSING - USAGE EXAMPLES                       ║
║                                                                    ║
║  Complete demonstrations of the OCR pipeline                      ║
║  From text extraction to final claim decision                     ║
║                                                                    ║
╚════════════════════════════════════════════════════════════════════╝
""")
    
    run_interactive_menu()
