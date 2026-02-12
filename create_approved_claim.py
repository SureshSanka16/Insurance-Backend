"""
Create APPROVED Claim PDF - With Correct Dates and Format
This will be APPROVED based on policy rules
"""

try:
    import pymupdf as fitz
except ImportError:
    import fitz  # Older PyMuPDF versions

def create_approved_claim_pdf():
    """Create a claim that will be APPROVED"""
    
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)
    
    # This claim will be APPROVED - all rules satisfied
    claim_data = """
═══════════════════════════════════════════════════════════════════
                    HEALTH INSURANCE CLAIM FORM
═══════════════════════════════════════════════════════════════════

CLAIM INFORMATION
─────────────────────────────────────────────────────────────────

Claim Number: CLM-2024-12345
Policy Number: POL987654321
Invoice Number: INV-2024-5678
Claim Date: 15-Jun-2024
Claim Submission Date: 20-Jun-2024


PATIENT INFORMATION
─────────────────────────────────────────────────────────────────

Patient Name: Rajesh Kumar
Age: 45 years
Contact: +91-9876543210


HOSPITAL DETAILS
─────────────────────────────────────────────────────────────────

Hospital Name: Apollo Hospitals
Doctor Name: Dr. Sharma
Department: General Surgery


ADMISSION DETAILS
─────────────────────────────────────────────────────────────────

Admission Date: 01-Jun-2024
Discharge Date: 05-Jun-2024
Total Days: 5 days


MEDICAL INFORMATION
─────────────────────────────────────────────────────────────────

Diagnosis: Acute Appendicitis
Treatment: Appendectomy Surgery
Procedure: Laparoscopic Appendectomy


FINANCIAL BREAKDOWN
─────────────────────────────────────────────────────────────────

Room Rent Per Day: Rs. 4,000
Total Room Charges: Rs. 20,000
Surgery Charges: Rs. 45,000
Doctor Consultation: Rs. 5,000
Anesthesia Charges: Rs. 8,000
Medicines: Rs. 5,000
Diagnostic Tests: Rs. 2,000

TOTAL CLAIM AMOUNT: Rs. 85,000


ADDITIONAL DETAILS
─────────────────────────────────────────────────────────────────

Pre-existing Condition: No
Accident Related: No
Number of Previous Claims: 0
Days Since Last Claim: 365
Duplicate Invoice: No


POLICY INFORMATION
─────────────────────────────────────────────────────────────────

Policy Start Date: 01-Jan-2024
Days Since Policy Start: 165 days


═══════════════════════════════════════════════════════════════════
                        END OF CLAIM FORM
═══════════════════════════════════════════════════════════════════
"""
    
    text_rect = fitz.Rect(30, 30, 565, 812)
    page.insert_textbox(
        text_rect, 
        claim_data,
        fontsize=10,
        fontname="helv",
        align=0
    )
    
    pdf_path = "approved_claim.pdf"
    doc.save(pdf_path)
    doc.close()
    
    print(f"✓ Created APPROVED claim PDF: {pdf_path}")
    print(f"\n{'='*70}")
    print("CLAIM DETAILS - WILL BE APPROVED")
    print(f"{'='*70}")
    print(f"Policy Number: POL987654321")
    print(f"Policy Start: 01-Jan-2024")
    print(f"Patient: Rajesh Kumar")
    print(f"Hospital: Apollo Hospitals ✓ (Network)")
    print(f"Diagnosis: Acute Appendicitis")
    print(f"Treatment: Appendectomy Surgery ✓ (Covered)")
    print(f"Claim Amount: Rs. 85,000")
    print(f"Room Rent: Rs. 4,000/day ✓ (Under Rs. 5,000 limit)")
    print(f"Admission: 01-Jun-2024")
    print(f"Discharge: 05-Jun-2024")
    print(f"Claim Submission: 20-Jun-2024 ✓ (15 days - within 30 day limit)")
    print(f"Days Since Policy: 165 days ✓ (After 30 day waiting period)")
    print(f"Previous Claims: 0")
    print(f"Pre-existing: No")
    print(f"Duplicate Invoice: No")
    print(f"\n{'='*70}")
    print("EXPECTED RESULT")
    print(f"{'='*70}")
    print(f"✅ Decision: APPROVED")
    print(f"✅ Risk Level: Low Risk")
    print(f"✅ Fraud Score: < 15%")
    print(f"✅ Payable Amount: Rs. 54,000")
    print(f"\nCalculation:")
    print(f"  Claim Amount: Rs. 85,000")
    print(f"  - Deductible: Rs. 25,000")
    print(f"  = Eligible: Rs. 60,000")
    print(f"  - Co-payment (10%): Rs. 6,000")
    print(f"  = PAYABLE: Rs. 54,000")
    
    return pdf_path

if __name__ == "__main__":
    create_approved_claim_pdf()
