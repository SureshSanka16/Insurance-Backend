"""
Create Perfect Claim PDF - All Fields Included
This script generates a properly formatted claim PDF for testing OCR
"""

import fitz  # PyMuPDF

def create_perfect_claim_pdf(output_path="perfect_claim.pdf"):
    """Create a PDF with all fields properly formatted for OCR"""
    
    # Create new PDF
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)  # A4 size
    
    # Claim content with ALL required fields
    claim_content = """
    ═══════════════════════════════════════════════════════════════
                    HEALTH INSURANCE CLAIM FORM
    ═══════════════════════════════════════════════════════════════
    
    CLAIM INFORMATION
    ───────────────────────────────────────────────────────────────
    Claim ID: CLM-2024-001
    Invoice Number: INV-2024-5678
    Policy Number: POL123456789
    
    
    PATIENT INFORMATION
    ───────────────────────────────────────────────────────────────
    Patient Name: Rajesh Kumar
    Age: 45 years
    Gender: Male
    Contact: +91-9876543210
    
    
    HOSPITAL DETAILS
    ───────────────────────────────────────────────────────────────
    Hospital Name: Apollo Hospitals
    Location: Mumbai, Maharashtra
    Doctor Name: Dr. Sharma
    Contact: +91-22-12345678
    
    
    ADMISSION & DISCHARGE
    ───────────────────────────────────────────────────────────────
    Admission Date: 15/01/2024
    Discharge Date: 20/01/2024
    Total Days: 5 days
    
    
    MEDICAL INFORMATION
    ───────────────────────────────────────────────────────────────
    Diagnosis: Acute Appendicitis
    Treatment: Appendectomy Surgery
    Room Type: Private AC Room
    
    
    FINANCIAL BREAKDOWN
    ───────────────────────────────────────────────────────────────
    Room Rent: Rs. 4,000 per day
    Doctor Fees: Rs. 15,000
    Surgery Charges: Rs. 45,000
    Medicines: Rs. 8,000
    Lab Tests: Rs. 5,000
    Other Charges: Rs. 8,000
    
    
    TOTAL CLAIM AMOUNT
    ───────────────────────────────────────────────────────────────
    Total Claim Amount: Rs. 85,000
    
    
    CLAIM SUBMISSION
    ───────────────────────────────────────────────────────────────
    Claim Date: 22/01/2024
    Submitted By: Rajesh Kumar
    
    
    ═══════════════════════════════════════════════════════════════
                    Patient Signature: _______________
                    Date: 22/01/2024
    ═══════════════════════════════════════════════════════════════
    """
    
    # Insert text into PDF
    text_rect = fitz.Rect(30, 30, 565, 812)
    page.insert_textbox(
        text_rect, 
        claim_content, 
        fontsize=10,
        fontname="helv",
        align=0  # Left align
    )
    
    # Save PDF
    doc.save(output_path)
    doc.close()
    
    print(f"✓ Created perfect claim PDF: {output_path}")
    print(f"\nThis PDF contains ALL required fields:")
    print("  ✓ Policy Number: POL123456789")
    print("  ✓ Patient Name: Rajesh Kumar")
    print("  ✓ Hospital Name: Apollo Hospitals")
    print("  ✓ Doctor Name: Dr. Sharma")
    print("  ✓ Admission Date: 15/01/2024")
    print("  ✓ Discharge Date: 20/01/2024")
    print("  ✓ Diagnosis: Acute Appendicitis")
    print("  ✓ Treatment: Appendectomy Surgery")
    print("  ✓ Room Rent: 4,000 per day")
    print("  ✓ Claim Amount: 85,000")
    print("  ✓ Invoice Number: INV-2024-5678")
    print("  ✓ Claim Date: 22/01/2024")
    
    print(f"\nNow you can:")
    print(f"  1. Upload '{output_path}' to http://localhost:8000/docs")
    print(f"  2. Use /submit-claim-ocr endpoint")
    print(f"  3. Select this file and click Execute")
    
    return output_path


def create_multiple_test_claims():
    """Create multiple test claim PDFs with different scenarios"""
    
    scenarios = [
        {
            "filename": "approved_claim.pdf",
            "data": {
                "claim_id": "CLM-2024-001",
                "patient": "Rajesh Kumar",
                "hospital": "Apollo Hospitals",
                "diagnosis": "Acute Appendicitis",
                "treatment": "Appendectomy Surgery",
                "amount": "85,000",
                "room_rent": "4,000",
                "admission": "15/01/2024",
                "discharge": "20/01/2024"
            }
        },
        {
            "filename": "high_amount_claim.pdf",
            "data": {
                "claim_id": "CLM-2024-002",
                "patient": "Priya Sharma",
                "hospital": "Fortis Healthcare",
                "diagnosis": "Cardiac Condition",
                "treatment": "Cardiac Surgery",
                "amount": "150,000",
                "room_rent": "5,000",
                "admission": "10/02/2024",
                "discharge": "18/02/2024"
            }
        },
        {
            "filename": "accident_claim.pdf",
            "data": {
                "claim_id": "CLM-2024-003",
                "patient": "Amit Patel",
                "hospital": "Max Healthcare",
                "diagnosis": "Fracture Femur",
                "treatment": "Surgery",
                "amount": "95,000",
                "room_rent": "4,500",
                "admission": "05/03/2024",
                "discharge": "12/03/2024"
            }
        }
    ]
    
    for scenario in scenarios:
        doc = fitz.open()
        page = doc.new_page()
        
        content = f"""
        HEALTH INSURANCE CLAIM FORM
        
        Claim ID: {scenario['data']['claim_id']}
        Policy Number: POL123456789
        
        Patient Name: {scenario['data']['patient']}
        Hospital Name: {scenario['data']['hospital']}
        
        Admission Date: {scenario['data']['admission']}
        Discharge Date: {scenario['data']['discharge']}
        
        Diagnosis: {scenario['data']['diagnosis']}
        Treatment: {scenario['data']['treatment']}
        
        Room Rent: Rs. {scenario['data']['room_rent']} per day
        Total Claim Amount: Rs. {scenario['data']['amount']}
        
        Claim Date: {scenario['data']['discharge']}
        """
        
        page.insert_textbox(fitz.Rect(50, 50, 545, 792), content, fontsize=12)
        doc.save(scenario['filename'])
        doc.close()
        
        print(f"✓ Created: {scenario['filename']}")


if __name__ == "__main__":
    print("="*70)
    print("CREATING PERFECT CLAIM PDF FOR OCR TESTING")
    print("="*70)
    
    # Create main perfect claim
    perfect_pdf = create_perfect_claim_pdf()
    
    print("\n" + "="*70)
    print("CREATING ADDITIONAL TEST CLAIMS")
    print("="*70)
    
    # Create additional test scenarios
    create_multiple_test_claims()
    
    print("\n" + "="*70)
    print("ALL PDFs CREATED SUCCESSFULLY!")
    print("="*70)
    print("\nYou now have:")
    print("  1. perfect_claim.pdf - Complete with all fields")
    print("  2. approved_claim.pdf - Normal appendicitis case")
    print("  3. high_amount_claim.pdf - High-value cardiac case")
    print("  4. accident_claim.pdf - Accident/injury case")
    
    print("\nUpload any of these to test the OCR system!")
