# 🚀 OCR Claims Processing - Quick Setup Guide

## Overview

This guide helps you set up and deploy the **complete OCR + ML + Agent pipeline** for processing health insurance claims from document images.

---

## 📋 Prerequisites

- Python 3.8+
- 4GB RAM minimum (8GB recommended)
- GPU (optional, but recommended for faster OCR)

---

## 🔧 Installation Steps

### Step 1: Clone/Navigate to Project

```bash
cd Demo-Agent
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv virtual
virtual\Scripts\activate

# Linux/Mac
python3 -m venv virtual
source virtual/bin/activate
```

### Step 3: Install Base Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- FastAPI (API server)
- LangGraph (Agent workflow)
- XGBoost (Fraud detection)
- Scikit-learn (Anomaly detection)
- **Transformers** (TR-OCR)
- **Torch** (Deep learning)
- **Pillow** (Image processing)
- **EasyOCR** (Fallback OCR)

### Step 4: Generate Training Data

```bash
python data/generate_fraud_dataset.py
```

Output: `data/fraud_dataset.csv` (500 records)

### Step 5: Train ML Models

```bash
# Train fraud detection model
python models/train_fraud_model.py

# Train anomaly detection model
python models/train_anomaly_model.py
```

Output:
- `models/fraud_model.pkl`
- `models/anomaly_model.pkl`
- `models/fraud_model_metadata.json`
- `models/anomaly_model_metadata.json`

### Step 6: Download TR-OCR Model

Run once to download TR-OCR model (~1.5 GB):

```bash
python -c "from ocr.trocr_extractor import TrOCRExtractor; TrOCRExtractor()"
```

This downloads `microsoft/trocr-base-printed` from HuggingFace.

### Step 7: Prepare Test Images

```bash
mkdir data/test_images
```

Place your claim form images in `data/test_images/`:
- Claim forms (JPG/PNG)
- Hospital invoices/bills (JPG/PNG)

---

## ✅ Verify Installation

### Test OCR Pipeline

```bash
python test_ocr_pipeline.py
```

Select from menu:
1. Test OCR Text Extraction
2. Test Text Parsing
3. Test Complete Pipeline
4. Test API OCR Endpoint
5. Generate Curl Examples
6. Run All Tests

### Quick Test (Text Parsing)

```bash
python -c "from test_ocr_pipeline import test_text_parsing; test_text_parsing()"
```

---

## 🚀 Start the API Server

### Development Mode

```bash
python app.py
```

Server starts at: `http://localhost:8000`

### Production Mode

```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
```

### Verify API

Open browser: http://localhost:8000/docs

You'll see:
- `/submit-claim` - JSON-based submission
- `/submit-claim-ocr` - **Image-based submission (NEW)**
- `/health` - Health check
- `/policy-info` - Policy details

---

## 📤 Submit a Claim with OCR

### Using Curl

```bash
curl -X POST http://localhost:8000/submit-claim-ocr \
  -F "claim_image=@data/test_images/claim_form.jpg" \
  -F "policy_id=IL-778-21" \
  -F "ocr_method=trocr"
```

### Using Python

```python
import requests

url = "http://localhost:8000/submit-claim-ocr"

with open("data/test_images/claim_form.jpg", "rb") as f:
    files = {"claim_image": ("claim.jpg", f, "image/jpeg")}
    data = {"policy_id": "IL-778-21", "ocr_method": "trocr"}
    
    response = requests.post(url, files=files, data=data)
    result = response.json()
    
    print(f"Decision: {result['decision']}")
    print(f"Payable: ₹{result['payable_amount']:,.2f}")
    print(f"Risk: {result['risk_level']}")
```

### Using Postman

1. **Method**: POST
2. **URL**: `http://localhost:8000/submit-claim-ocr`
3. **Body**: form-data
   - `claim_image` (File): Select image
   - `policy_id` (Text): IL-778-21
   - `ocr_method` (Text): trocr
4. **Send**

---

## 📊 Understanding the Response

```json
{
  "claim_id": "CLM-2024-12345",
  "decision": "Approved",
  "payable_amount": 75000.0,
  "fraud_score": 0.12,
  "anomaly_flag": 1,
  "anomaly_score": 0.68,
  "risk_level": "Low Risk",
  "fraud_indicators": [],
  "coverage_issues": [],
  "explanation": "Claim approved based on policy coverage...",
  "payment_breakdown": {
    "total_claim": 90000.0,
    "covered_amount": 85000.0,
    "deductible": 5000.0,
    "co_payment": 5000.0,
    "payable": 75000.0
  },
  "ocr_metadata": {
    "extraction_method": "trocr",
    "text_length": 450,
    "fields_extracted": [
      "claim_id", "patient_name", "hospital_name",
      "diagnosis", "claim_amount", ...
    ],
    "validation_passed": true,
    "missing_fields": []
  },
  "extracted_claim": {
    "claim_id": "CLM-2024-12345",
    "patient_name": "John Doe",
    "hospital_name": "Apollo Hospitals",
    ...
  },
  "processed_at": "2024-01-15T10:30:00"
}
```

### Key Fields

| Field | Description |
|-------|-------------|
| `decision` | **Approved** / Rejected / Manual Review |
| `payable_amount` | Final amount to be paid (₹) |
| `fraud_score` | Fraud probability (0-1, lower is better) |
| `anomaly_flag` | -1 (anomaly) / 1 (normal) |
| `risk_level` | Low / Medium / High / Critical |
| `ocr_metadata` | OCR extraction details |
| `extracted_claim` | Structured claim JSON from OCR |

---

## 🧪 Testing Examples

### Scenario 1: Low Risk Claim
```bash
# Normal legitimate claim
curl -X POST http://localhost:8000/submit-claim-ocr \
  -F "claim_image=@data/test_images/legitimate_claim.jpg" \
  -F "policy_id=IL-778-21"
```

Expected:
- Decision: **Approved**
- Risk: **Low Risk**

### Scenario 2: High Risk Claim
```bash
# Suspicious patterns detected
curl -X POST http://localhost:8000/submit-claim-ocr \
  -F "claim_image=@data/test_images/suspicious_claim.jpg" \
  -F "policy_id=IL-778-21"
```

Expected:
- Decision: **Manual Review**
- Risk: **High Risk**

### Scenario 3: With Invoice
```bash
# Claim + Invoice for better accuracy
curl -X POST http://localhost:8000/submit-claim-ocr \
  -F "claim_image=@data/test_images/claim_form.jpg" \
  -F "invoice_image=@data/test_images/hospital_bill.jpg" \
  -F "policy_id=IL-778-21"
```

---

## 🔍 Monitoring OCR Quality

### Check Validation Status

```python
result = requests.post(...).json()

if result['ocr_metadata']['validation_passed']:
    print("✓ All required fields extracted")
else:
    missing = result['ocr_metadata']['missing_fields']
    print(f"⚠ Missing: {', '.join(missing)}")
```

### Improve OCR Accuracy

1. **Better Image Quality**
   - Min 300 DPI resolution
   - Clear, non-blurry images
   - Proper lighting

2. **Image Preprocessing**
   ```python
   from PIL import Image, ImageEnhance
   
   img = Image.open("claim.jpg")
   img = img.convert('L')  # Grayscale
   enhancer = ImageEnhance.Contrast(img)
   img = enhancer.enhance(2)  # Increase contrast
   img.save("enhanced.jpg")
   ```

3. **Try Alternative OCR**
   ```bash
   curl -X POST http://localhost:8000/submit-claim-ocr \
     -F "claim_image=@claim.jpg" \
     -F "ocr_method=easyocr"  # Use EasyOCR instead
   ```

---

## ⚙️ Configuration

### OCR Settings

Edit `ocr/trocr_extractor.py`:

```python
# Use different model
extractor = TrOCRExtractor(
    model_name="microsoft/trocr-large-printed"  # Larger, more accurate
)

# Force CPU (if GPU issues)
extractor = TrOCRExtractor(device="cpu")
```

### Parser Settings

Edit `ocr/text_parser.py`:

```python
# Add custom field pattern
parser = ClaimTextParser()
parser.patterns['patient_age'] = r'Age:\s*(\d+)'
```

### Agent Settings

Edit `config/policy.json`:

```json
{
  "max_coverage": 500000,
  "deductible": 5000,
  "co_payment_percentage": 10,
  ...
}
```

---

## 🐛 Troubleshooting

### Issue: TR-OCR not downloading

**Solution**:
```bash
# Manual download
python -c "from transformers import TrOCRProcessor, VisionEncoderDecoderModel; \
TrOCRProcessor.from_pretrained('microsoft/trocr-base-printed'); \
VisionEncoderDecoderModel.from_pretrained('microsoft/trocr-base-printed')"
```

### Issue: GPU Out of Memory

**Solution**:
```bash
# Use CPU mode
export CUDA_VISIBLE_DEVICES=-1  # Linux
set CUDA_VISIBLE_DEVICES=-1     # Windows
```

### Issue: Poor OCR Results

**Solutions**:
1. Check image quality (use 300+ DPI)
2. Preprocess image (contrast, grayscale)
3. Try EasyOCR: `ocr_method=easyocr`

### Issue: API Timeout

**Solution**:
```python
# Increase timeout in requests
response = requests.post(url, files=files, timeout=120)
```

### Issue: Missing Fields

**Solution**: Add custom patterns
```python
from ocr.text_parser import ClaimTextParser

parser = ClaimTextParser()
parser.patterns['your_field'] = r'Your Pattern: (\w+)'
```

---

## 📚 Documentation

- **Complete OCR Guide**: [OCR_GUIDE.md](OCR_GUIDE.md)
- **Anomaly Detection**: [ANOMALY_DETECTION_GUIDE.md](ANOMALY_DETECTION_GUIDE.md)
- **Testing Guide**: [TEST_CLAIMS_GUIDE.md](TEST_CLAIMS_GUIDE.md)
- **API Examples**: [FASTAPI_TEST_EXAMPLES.md](FASTAPI_TEST_EXAMPLES.md)

---

## 🎯 Next Steps

1. ✅ **Setup Complete** - You're ready to process claims!

2. 📸 **Add Test Images** - Place claim forms in `data/test_images/`

3. 🧪 **Run Tests** - Use `test_ocr_pipeline.py` to verify

4. 🚀 **Deploy** - Start API with `python app.py`

5. 📤 **Submit Claims** - Use curl/Python/Postman to test

6. 🔧 **Customize** - Adjust OCR patterns, ML models, policies

---

## 🎉 You're Ready!

The complete OCR + ML + Agent pipeline is now set up and ready to process health insurance claims from document images!

### Quick Command Summary

```bash
# Start virtual environment
virtual\Scripts\activate  # Windows
source virtual/bin/activate  # Linux/Mac

# Start API
python app.py

# Test OCR pipeline
python test_ocr_pipeline.py

# Submit claim via OCR
curl -X POST http://localhost:8000/submit-claim-ocr \
  -F "claim_image=@data/test_images/claim.jpg" \
  -F "policy_id=IL-778-21"
```

**API Docs**: http://localhost:8000/docs

Happy Processing! 🎊
