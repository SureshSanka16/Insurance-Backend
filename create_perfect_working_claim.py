"""
Create a Perfect Claim PDF with Embedded Text
This PDF will work with the OCR system and extract all fields correctly
"""

import pymupdf as fitz
from datetime import datetime, timedelta

def create_perfect_claim_pdf():
    """Create a claim PDF with all required fields in proper format"""
    
    # Create PDF document
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)  # A4 size
    
    # Define claim data
    claim_data = """
═══════════════════════════════════════════════════════════════════
                    HEALTH INSURANCE CLAIM FORM
═══════════════════════════════════════════════════════════════════

CLAIM INFORMATION
─────────────────────────────────────────────────────────────────

Claim Number: CLM-2024-12345
Policy Number: POL987654321
Invoice Number: INV-2024-5678
Claim Date: 2024-06-15


PATIENT INFORMATION
─────────────────────────────────────────────────────────────────

Patient Name: Rajesh Kumar
Age: 45 years
Contact: +91-9876543210
Email: rajesh.kumar@email.com


HOSPITAL DETAILS
─────────────────────────────────────────────────────────────────

Hospital Name: Apollo Hospitals
Hospital Address: Mumbai, Maharashtra
Doctor Name: Dr. Sharma
Department: General Surgery


ADMISSION DETAILS
─────────────────────────────────────────────────────────────────

Admission Date: 2024-06-01
Discharge Date: 2024-06-05
Total Days: 5 days
Room Type: Private AC Room


MEDICAL INFORMATION
─────────────────────────────────────────────────────────────────

Diagnosis: Acute Appendicitis
Treatment: Appendectomy Surgery
Procedure: Laparoscopic Appendectomy
Surgery Date: 2024-06-02


FINANCIAL BREAKDOWN
─────────────────────────────────────────────────────────────────

Room Charges: Rs 4000 per day
Room Rent Total: Rs 20000
Doctor Consultation: Rs 5000
Surgery Charges: Rs 45000
Anesthesia: Rs 8000
Medicines: Rs 5000
Diagnostic Tests: Rs 2000

Total Claim Amount: Rs 85000


ADDITIONAL INFORMATION
─────────────────────────────────────────────────────────────────

Pre-existing Condition: No
Accident Related: No
Documents Attached: Yes
Claim Submission Date: 2024-06-20


DECLARATION
─────────────────────────────────────────────────────────────────

I hereby declare that the above information is true and correct
to the best of my knowledge.

Patient Signature: _________________
Date: 2024-06-20


═══════════════════════════════════════════════════════════════════
                        END OF CLAIM FORM
═══════════════════════════════════════════════════════════════════
"""
    
    # Add text to page
    text_rect = fitz.Rect(30, 30, 565, 812)
    page.insert_textbox(
        text_rect, 
        claim_data,
        fontsize=9,
        fontname="helv",
        align=0,
        color=(0, 0, 0)
    )
    
    # Save PDF
    pdf_path = "perfect_working_claim.pdf"
    doc.save(pdf_path)
    doc.close()
    
    print(f"✓ Created perfect claim PDF: {pdf_path}")
    print(f"\n{'='*70}")
    print("CLAIM DETAILS")
    print(f"{'='*70}")
    print(f"Policy Number: POL987654321")
    print(f"Patient Name: Rajesh Kumar")
    print(f"Hospital: Apollo Hospitals (Network Hospital)")
    print(f"Diagnosis: Acute Appendicitis")
    print(f"Treatment: Appendectomy Surgery")
    print(f"Claim Amount: Rs 85,000")
    print(f"Room Rent: Rs 4,000 per day")
    print(f"Admission: 2024-06-01")
    print(f"Discharge: 2024-06-05")
    print(f"Doctor: Dr. Sharma")
    print(f"Invoice: INV-2024-5678")
    print(f"Claim Number: CLM-2024-12345")
    print(f"\n{'='*70}")
    print("EXPECTED RESULT")
    print(f"{'='*70}")
    print(f"Decision: APPROVED")
    print(f"Risk Level: Low Risk")
    print(f"Fraud Score: < 20%")
    print(f"Payable Amount: ~Rs 54,000 (after deductible + co-payment)")
    print(f"\nDeductible: Rs 25,000")
    print(f"Remaining: Rs 60,000")
    print(f"Co-payment (10%): Rs 6,000")
    print(f"Final Payable: Rs 54,000")
    print(f"\n{'='*70}")
    print("\nNow upload this PDF to /submit-claim-ocr endpoint!")
    print("File: perfect_working_claim.pdf")
    
    return pdf_path

if __name__ == "__main__":
    create_perfect_claim_pdf()
