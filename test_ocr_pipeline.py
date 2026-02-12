"""
Test OCR Claim Processing Pipeline
Complete end-to-end testing for image-based claim submission
"""

import json
import requests
from pathlib import Path
from typing import Dict, Optional


def test_ocr_extraction():
    """Test OCR text extraction only"""
    print("="*70)
    print("TEST 1: OCR TEXT EXTRACTION")
    print("="*70)
    
    try:
        from ocr.trocr_extractor import TrOCRExtractor
        
        # Initialize extractor
        print("\nInitializing TR-OCR extractor...")
        extractor = TrOCRExtractor()
        
        # Test with sample images
        test_images_dir = Path("data/test_images")
        
        if not test_images_dir.exists():
            print("\n⚠ Test images directory not found")
            print(f"Please create: {test_images_dir}")
            print("And place claim form images there")
            return
        
        # Find test images
        image_files = list(test_images_dir.glob("*.jpg")) + list(test_images_dir.glob("*.png"))
        
        if not image_files:
            print(f"\n⚠ No images found in {test_images_dir}")
            return
        
        print(f"\nFound {len(image_files)} test images")
        
        for img_path in image_files[:3]:  # Test first 3 images
            print(f"\n{'='*70}")
            print(f"Extracting: {img_path.name}")
            print('='*70)
            
            text = extractor.extract_text_from_image(str(img_path))
            
            print(f"\nExtracted Text ({len(text)} chars):")
            print("-"*70)
            print(text[:500])  # First 500 chars
            if len(text) > 500:
                print(f"... ({len(text) - 500} more characters)")
        
        print("\n✓ OCR extraction test complete")
        
    except ImportError as e:
        print(f"\n✗ OCR modules not available: {e}")
        print("\nPlease install: pip install transformers torch pillow")
    except Exception as e:
        print(f"\n✗ Error: {e}")


def test_text_parsing():
    """Test text parsing to structured JSON"""
    print("\n" + "="*70)
    print("TEST 2: TEXT PARSING")
    print("="*70)
    
    try:
        from ocr.text_parser import ClaimTextParser
        
        # Sample OCR text
        sample_text = """
        HEALTH INSURANCE CLAIM FORM
        
        Claim Number: CLM-2024-12345
        Policy Number: IL-778-21
        
        Patient Name: John Doe
        Admission Date: 15/01/2024
        Discharge Date: 20/01/2024
        
        Hospital: Apollo Hospitals, Mumbai
        Doctor: Dr. Sharma
        
        Diagnosis: Acute Appendicitis
        Treatment: Appendectomy Surgery
        
        ITEMIZED BILL
        Consultation Fee: Rs. 2,000
        Surgery Charges: Rs. 45,000
        Room Charges: Rs. 8,000 per day (5 days)
        Medicines: Rs. 3,000
        Total Amount: Rs. 90,000
        """
        
        print("\nParsing sample claim text...")
        parser = ClaimTextParser()
        
        claim_json = parser.parse_text_to_claim(sample_text, policy_id="IL-778-21")
        
        print("\nExtracted Claim JSON:")
        print("-"*70)
        print(json.dumps(claim_json, indent=2))
        
        # Validate
        is_valid, missing_fields = parser.validate_extracted_claim(claim_json)
        
        print("\nValidation Result:")
        print("-"*70)
        if is_valid:
            print("✓ All required fields extracted")
        else:
            print(f"⚠ Missing fields: {', '.join(missing_fields)}")
        
        print("\n✓ Text parsing test complete")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")


def test_complete_pipeline():
    """Test complete OCR pipeline with agent"""
    print("\n" + "="*70)
    print("TEST 3: COMPLETE OCR PIPELINE")
    print("="*70)
    
    try:
        from ocr.claim_processor import OCRClaimProcessor
        
        # Initialize processor
        print("\nInitializing OCR Claim Processor...")
        processor = OCRClaimProcessor()
        
        # Test with sample images
        test_images_dir = Path("data/test_images")
        
        if not test_images_dir.exists():
            print("\n⚠ Test images directory not found")
            return
        
        image_files = list(test_images_dir.glob("*.jpg")) + list(test_images_dir.glob("*.png"))
        
        if not image_files:
            print(f"\n⚠ No images found in {test_images_dir}")
            return
        
        # Process first image
        test_image = image_files[0]
        print(f"\nProcessing: {test_image.name}")
        
        result = processor.process_claim_from_images(
            str(test_image),
            policy_id="IL-778-21"
        )
        
        # Display summary
        print("\n" + processor.get_processing_summary(result))
        
        print("\n✓ Complete pipeline test complete")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")


def test_api_ocr_endpoint():
    """Test FastAPI OCR endpoint"""
    print("\n" + "="*70)
    print("TEST 4: FASTAPI OCR ENDPOINT")
    print("="*70)
    
    api_url = "http://localhost:8000/submit-claim-ocr"
    
    # Check if API is running
    try:
        health_response = requests.get("http://localhost:8000/health", timeout=2)
        if health_response.status_code != 200:
            print("\n⚠ API is not running")
            print("\nStart API with: python app.py")
            return
    except requests.exceptions.RequestException:
        print("\n⚠ Cannot connect to API at http://localhost:8000")
        print("\nStart API with: python app.py")
        return
    
    print("\n✓ API is running")
    
    # Find test image
    test_images_dir = Path("data/test_images")
    
    if not test_images_dir.exists():
        print("\n⚠ Test images directory not found")
        return
    
    image_files = list(test_images_dir.glob("*.jpg")) + list(test_images_dir.glob("*.png"))
    
    if not image_files:
        print(f"\n⚠ No images found in {test_images_dir}")
        return
    
    test_image = image_files[0]
    
    print(f"\nUploading claim image: {test_image.name}")
    
    # Prepare request
    with open(test_image, 'rb') as f:
        files = {
            'claim_image': (test_image.name, f, 'image/jpeg')
        }
        data = {
            'policy_id': 'IL-778-21',
            'ocr_method': 'trocr'
        }
        
        print("\nSending request to API...")
        response = requests.post(api_url, files=files, data=data, timeout=60)
    
    if response.status_code == 200:
        result = response.json()
        
        print("\n✓ API Response:")
        print("-"*70)
        print(f"Claim ID: {result.get('claim_id', 'N/A')}")
        print(f"Decision: {result.get('decision', 'N/A')}")
        print(f"Payable Amount: ₹{result.get('payable_amount', 0):,.2f}")
        print(f"Fraud Score: {result.get('fraud_score', 0):.4f}")
        print(f"Risk Level: {result.get('risk_level', 'Unknown')}")
        
        if result.get('ocr_metadata'):
            meta = result['ocr_metadata']
            print(f"\nOCR Metadata:")
            print(f"  Method: {meta.get('extraction_method')}")
            print(f"  Text Length: {meta.get('text_length')} chars")
            print(f"  Validation: {'✓ PASS' if meta.get('validation_passed') else '✗ FAIL'}")
            if meta.get('missing_fields'):
                print(f"  Missing: {', '.join(meta['missing_fields'])}")
        
        print("\n✓ API test complete")
    else:
        print(f"\n✗ API Error {response.status_code}")
        print(response.text)


def generate_curl_examples():
    """Generate curl command examples for OCR endpoint"""
    print("\n" + "="*70)
    print("CURL EXAMPLES FOR OCR ENDPOINT")
    print("="*70)
    
    examples = [
        {
            "title": "Basic OCR Claim Submission",
            "command": """curl -X POST http://localhost:8000/submit-claim-ocr \\
  -F "claim_image=@data/test_images/claim_form.jpg" \\
  -F "policy_id=IL-778-21" \\
  -F "ocr_method=trocr"
"""
        },
        {
            "title": "OCR with Invoice Image",
            "command": """curl -X POST http://localhost:8000/submit-claim-ocr \\
  -F "claim_image=@data/test_images/claim_form.jpg" \\
  -F "invoice_image=@data/test_images/invoice.jpg" \\
  -F "policy_id=IL-778-21" \\
  -F "ocr_method=trocr"
"""
        },
        {
            "title": "OCR with EasyOCR",
            "command": """curl -X POST http://localhost:8000/submit-claim-ocr \\
  -F "claim_image=@data/test_images/claim_form.jpg" \\
  -F "ocr_method=easyocr"
"""
        },
        {
            "title": "Pretty Print JSON Response",
            "command": """curl -X POST http://localhost:8000/submit-claim-ocr \\
  -F "claim_image=@data/test_images/claim_form.jpg" \\
  -F "policy_id=IL-778-21" | python -m json.tool
"""
        }
    ]
    
    for i, example in enumerate(examples, 1):
        print(f"\n{i}. {example['title']}")
        print("-"*70)
        print(example['command'])
    
    print("\n" + "="*70)


def run_all_tests():
    """Run all OCR tests"""
    print("\n" + "="*70)
    print("RUNNING ALL OCR PIPELINE TESTS")
    print("="*70)
    
    # Test 1: OCR Extraction
    test_ocr_extraction()
    
    # Test 2: Text Parsing
    test_text_parsing()
    
    # Test 3: Complete Pipeline
    test_complete_pipeline()
    
    # Test 4: API Endpoint
    test_api_ocr_endpoint()
    
    # Generate curl examples
    generate_curl_examples()
    
    print("\n" + "="*70)
    print("ALL TESTS COMPLETE")
    print("="*70)


def interactive_test_menu():
    """Interactive test menu"""
    while True:
        print("\n" + "="*70)
        print("OCR PIPELINE TEST MENU")
        print("="*70)
        print("\n1. Test OCR Text Extraction")
        print("2. Test Text Parsing")
        print("3. Test Complete Pipeline")
        print("4. Test API OCR Endpoint")
        print("5. Generate Curl Examples")
        print("6. Run All Tests")
        print("0. Exit")
        
        choice = input("\nSelect test (0-6): ").strip()
        
        if choice == "0":
            print("\nExiting...")
            break
        elif choice == "1":
            test_ocr_extraction()
        elif choice == "2":
            test_text_parsing()
        elif choice == "3":
            test_complete_pipeline()
        elif choice == "4":
            test_api_ocr_endpoint()
        elif choice == "5":
            generate_curl_examples()
        elif choice == "6":
            run_all_tests()
        else:
            print("\n⚠ Invalid choice")
        
        input("\nPress Enter to continue...")


if __name__ == "__main__":
    interactive_test_menu()
