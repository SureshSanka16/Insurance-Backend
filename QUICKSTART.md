# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### 1. Install Dependencies

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run Automated Setup

```powershell
python setup.py
```

This will:
- Generate 5,000 synthetic claims with fraud labels
- Train XGBoost fraud detection model (~95% accuracy)
- Create FAISS vector index for RAG
- Test all components

### 3. Start the API Server

```powershell
python app.py
```

Server runs at: http://localhost:8000

### 4. Test with Sample Claims

Open a new terminal:

```powershell
python test_api.py
```

Or use curl:

```powershell
# Legitimate claim (should approve)
curl -X POST "http://localhost:8000/submit-claim" -H "Content-Type: application/json" -d @sample_claims/legitimate_claim.json

# Fraudulent claim (should flag for manual review)
curl -X POST "http://localhost:8000/submit-claim" -H "Content-Type: application/json" -d @sample_claims/fraudulent_claim.json

# Rejected claim (waiting period violation)
curl -X POST "http://localhost:8000/submit-claim" -H "Content-Type: application/json" -d @sample_claims/rejected_claim.json
```

### 5. Explore API Documentation

Visit: http://localhost:8000/docs

Interactive Swagger UI with:
- Try out endpoints
- See request/response schemas
- Test directly in browser

## 📊 What Each Decision Means

### ✅ Approved
- Claim passes all validations
- Fraud score < 0.7
- Payable amount calculated after deductible (₹25,000) and co-payment (10%)

### ⚠️ Manual Review
- Fraud score > 0.7 (High Risk)
- Requires human investigation
- Common triggers:
  - Blacklisted hospital
  - Claim exceeds coverage
  - Duplicate invoices
  - Suspicious patterns

### ❌ Rejected
- Failed coverage validation
- Common reasons:
  - Waiting period violation
  - Excluded treatment
  - Late submission (>30 days)
  - Pre-existing condition (within 2 years)

## 🔍 Understanding the Response

```json
{
  "decision": "Approved",
  "payable_amount": 54000.00,
  "fraud_score": 0.2341,
  "risk_level": "Low Risk",
  "fraud_indicators": [],
  "coverage_issues": [],
  "payment_breakdown": {
    "original_claim_amount": 85000,
    "deductible": 25000,
    "amount_after_deductible": 60000,
    "co_payment_amount": 6000,
    "final_payable_amount": 54000
  }
}
```

**Calculation**: 85,000 - 25,000 (deductible) = 60,000 - 6,000 (10% co-pay) = **₹54,000**

## 🛠️ Troubleshooting

**Port 8000 already in use?**
```powershell
# Change port in app.py, line at bottom:
uvicorn.run("app:app", port=8001)
```

**Model not found error?**
```powershell
cd data
python generate_fraud_dataset.py
cd ..\models
python train_fraud_model.py
cd ..
```

**Import errors?**
```powershell
# Ensure you're in project root and venv is active
pwd  # Should show .../Demo-Agent
venv\Scripts\activate
```

## 📚 Learn More

- Full documentation: [README.md](README.md)
- API docs: http://localhost:8000/docs
- Policy details: [config/policy.json](config/policy.json)

## 🎯 Next Steps

1. **Customize Policy**: Edit `config/policy.json`
2. **Modify Fraud Rules**: Update `data/generate_fraud_dataset.py`
3. **Retrain Model**: Run `python models/train_fraud_model.py`
4. **Integrate**: Use API endpoints in your application
5. **Extend**: Add new features to the agent workflow

---

Happy coding! 🎉
