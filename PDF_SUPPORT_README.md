# PDF Support Added to OCR System

## Summary
System now accepts **PDF files** in addition to images for claim processing. PDFs are usually better quality than images!

## What Changed

### 1. OCR Extractor - Now Handles PDFs
**File:** [ocr/trocr_extractor.py](ocr/trocr_extractor.py)
- ✓ Added PyMuPDF (fitz) import for PDF handling
- ✓ New method: `extract_text_from_pdf()` - Extract from PDF files
- ✓ New method: `extract_text_from_pdf_bytes()` - Extract from uploaded PDFs
- ✓ **Smart extraction:** First tries to get embedded text (fast!), then falls back to OCR if needed
- ✓ Processes multi-page PDFs (renders at 300 DPI)

### 2. FastAPI Endpoint - Updated for PDFs
**File:** [app.py](app.py)
- ✓ Changed parameter names: `claim_file` and `invoice_file` (instead of claim_image/invoice_image)
- ✓ Auto-detects file type: checks `.pdf` extension or `application/pdf` content type
- ✓ Passes file type to OCR processor
- ✓ Updated endpoint description to mention PDF support

### 3. Agent - PDF Processing Support
**File:** [src/agent.py](src/agent.py)
- ✓ New parameters: `claim_file_type` and `invoice_file_type`
- ✓ Backward compatible: Still supports old parameter names
- ✓ Routes to correct extraction method based on file type
- ✓ Works with both file paths and bytes (API uploads)

### 4. Dependencies
**File:** [requirements.txt](requirements.txt)
- ✓ Added `pymupdf>=1.23.0` for PDF handling
- ✓ Already installed in virtual environment

## How to Use

### Option 1: API (Swagger UI)
1. Go to http://localhost:8000/docs
2. Find `/submit-claim-ocr` endpoint
3. Click "Try it out"
4. Upload your PDF files:
   - `claim_file`: Your claim form PDF (required)
   - `invoice_file`: Hospital invoice PDF (optional)
5. Enter policy_id (optional)
6. Click "Execute"

### Option 2: Python Code
```python
from src.agent import InsuranceClaimsAgent

agent = InsuranceClaimsAgent("config/policy.json")

# Process PDF files
result = agent.process_claim_with_ocr(
    claim_image_path="my_claim.pdf",
    invoice_image_path="invoice.pdf",
    policy_id="POL123456789",
    ocr_method="trocr",
    claim_file_type="pdf",
    invoice_file_type="pdf"
)

print(result['decision'])  # APPROVED/REJECTED
```

### Option 3: Create Your Own PDF
```python
# Create a simple PDF with claim data
import fitz  # PyMuPDF

doc = fitz.open()
page = doc.new_page()

claim_text = """
HEALTH INSURANCE CLAIM FORM

Policy Number: POL123456789
Patient Name: John Doe
Hospital: City Hospital
Diagnosis: Appendicitis
Treatment: Surgery
Claim Amount: ₹50,000
Date: 2024-01-15
"""

page.insert_textbox(fitz.Rect(50, 50, 545, 792), claim_text, fontsize=12)
doc.save("my_claim.pdf")
doc.close()

# Now upload this PDF to the API!
```

## Why PDFs Are Better Than Images

### ✅ Advantages of PDFs:
1. **Embedded Text:** If PDF has text (not scanned), extraction is instant and 100% accurate
2. **Higher Quality:** No compression artifacts or quality loss
3. **Professional:** Most hospitals/companies generate PDFs from systems
4. **Multi-page:** Can include multiple pages in one file
5. **Consistent Format:** PDFs maintain formatting across devices

### ⚠️ Image Issues:
- Low resolution (72 DPI screenshots won't work well)
- JPEG compression artifacts confuse OCR
- Photos may have perspective distortion
- Need high DPI (300+) for good OCR results

## System Behavior

### For PDFs with Embedded Text:
```
1. Fast extraction (< 1 second)
2. 100% accurate text
3. No OCR model loading needed
4. Instant parsing to claim JSON
✓ Best option!
```

### For Scanned PDFs (images in PDF):
```
1. Converts pages to 300 DPI images
2. Loads TR-OCR model (~40 seconds first time)
3. Runs OCR on each page
4. Combines results
✓ Still works, just slower
```

### For Regular Images:
```
1. Loads TR-OCR model
2. Processes image directly
3. Quality depends on image DPI
⚠️ Works but needs high-quality images
```

## Testing

### Test with sample PDF:
```bash
# Run the PDF test script
python test_pdf_ocr.py
```

This will:
- Create a sample PDF with claim data
- Extract text (embedded)
- Parse to claim JSON
- Show results

### Check if PDF has embedded text:
```python
import fitz
doc = fitz.open("your_file.pdf")
text = doc[0].get_text()  # Get first page text
print(f"Found {len(text)} characters")
doc.close()

# If len(text) > 50: PDF has embedded text (fast extraction)
# If len(text) < 50: Scanned PDF (will use OCR)
```

## API Response Example

```json
{
  "decision": "APPROVED",
  "payable_amount": 85750.0,
  "fraud_probability": 0.08,
  "anomaly_score": 0.15,
  "ocr_metadata": {
    "ocr_method": "trocr",
    "extracted_text_length": 456,
    "extraction_quality": "high",
    "file_types": {
      "claim_file": "pdf",
      "invoice_file": "pdf"
    }
  },
  "extracted_claim": {
    "policy_number": "POL123456789",
    "patient_name": "John Doe",
    "hospital_name": "City Hospital",
    "diagnosis": "Appendicitis",
    "treatment": "Surgery",
    "claim_amount": 95000.0,
    "admission_date": "2024-01-15",
    "discharge_date": "2024-01-20"
  }
}
```

## Next Steps

1. **Create a Proper PDF:** Use Word/Google Docs to create a claim form, then export as PDF
2. **Test with API:** Upload your PDF via Swagger UI
3. **Check Extraction:** Look at `extracted_claim` in response to see what fields were detected
4. **Iterate:** If fields are missing, make sure they're clearly labeled in the PDF

## File Structure

```
Demo-Agent/
├── ocr/
│   ├── trocr_extractor.py     # ✓ Updated with PDF support
│   ├── text_parser.py          # ✓ Already handles parsed text
│   └── claim_processor.py      # ✓ No changes needed
├── src/
│   └── agent.py                # ✓ Updated to accept PDFs
├── app.py                      # ✓ Updated endpoint for PDFs
├── requirements.txt            # ✓ Added pymupdf
├── test_pdf_ocr.py            # ✓ NEW: PDF testing script
└── sample_claim.pdf            # ✓ Generated by test script
```

## Quick Start

```bash
# 1. Install dependency
pip install pymupdf

# 2. Start server
python app.py

# 3. Open browser
http://localhost:8000/docs

# 4. Upload your PDF!
# Click /submit-claim-ocr → Try it out → Upload PDF → Execute
```

---

**Status:** ✅ PDF support fully implemented and ready to use!

**Recommendation:** Create PDFs from Word/Google Docs for best OCR results. Much better than image screenshots!
