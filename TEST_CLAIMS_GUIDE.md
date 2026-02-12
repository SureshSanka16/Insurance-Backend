# Test Claims Examples - Quick Reference

## 🧪 Testing Methods

### Method 1: Python Script (Recommended)
```powershell
# Activate environment
.\virtual\Scripts\activate

# Run interactive test utility
python test_claims_examples.py
```

### Method 2: Direct API Testing
```powershell
# Start the API server first
python app.py

# In another terminal, use curl or test script
```

### Method 3: Using the Agent Directly
```powershell
python src/agent.py
```

---

## 📋 Test Scenarios

### 1. **Low Risk Claim** ✅
Expected: Approved, Low Risk, ~₹32,500 payable

```bash
curl -X POST "http://localhost:8000/submit-claim" \
  -H "Content-Type: application/json" \
  -d '{
    "claim_id": "CLM-LOW-001",
    "claim_amount": 45000,
    "policy_start_date": "2023-01-01",
    "claim_date": "2024-06-15",
    "discharge_date": "2024-06-10",
    "claim_submission_date": "2024-06-15",
    "hospital_name": "Apollo Hospitals",
    "room_rent_per_day": 3000,
    "diagnosis": "Acute Appendicitis",
    "treatment": "Appendectomy Surgery",
    "num_previous_claims": 1,
    "days_since_last_claim": 180,
    "pre_existing_condition": false,
    "duplicate_invoice": false,
    "is_accident": false
  }'
```

---

### 2. **Medium Risk Claim** ⚠️
Expected: Approved, Medium Risk

```bash
curl -X POST "http://localhost:8000/submit-claim" \
  -H "Content-Type: application/json" \
  -d '{
    "claim_id": "CLM-MEDIUM-001",
    "claim_amount": 120000,
    "policy_start_date": "2023-06-01",
    "claim_date": "2024-06-15",
    "discharge_date": "2024-06-10",
    "claim_submission_date": "2024-06-25",
    "hospital_name": "City Hospital",
    "room_rent_per_day": 6000,
    "diagnosis": "Cardiac Issue",
    "treatment": "Cardiac Surgery",
    "num_previous_claims": 3,
    "days_since_last_claim": 60,
    "pre_existing_condition": false,
    "duplicate_invoice": false,
    "is_accident": false
  }'
```

---

### 3. **High Risk Claim** 🚨
Expected: Manual Review, High Risk

```bash
curl -X POST "http://localhost:8000/submit-claim" \
  -H "Content-Type: application/json" \
  -d '{
    "claim_id": "CLM-HIGH-001",
    "claim_amount": 350000,
    "policy_start_date": "2024-01-01",
    "claim_date": "2024-02-01",
    "discharge_date": "2024-01-28",
    "claim_submission_date": "2024-02-15",
    "hospital_name": "Suspicious Clinic",
    "room_rent_per_day": 12000,
    "diagnosis": "Complex Surgery",
    "treatment": "Multiple Procedures",
    "num_previous_claims": 5,
    "days_since_last_claim": 15,
    "pre_existing_condition": true,
    "duplicate_invoice": true,
    "is_accident": false
  }'
```

---

### 4. **Anomalous Pattern** 🔍
Expected: Medium Risk (Anomalous), anomaly_flag = -1

```bash
curl -X POST "http://localhost:8000/submit-claim" \
  -H "Content-Type: application/json" \
  -d '{
    "claim_id": "CLM-ANOMALY-001",
    "claim_amount": 280000,
    "policy_start_date": "2020-01-01",
    "claim_date": "2024-06-15",
    "discharge_date": "2024-06-10",
    "claim_submission_date": "2024-06-16",
    "hospital_name": "Specialty Hospital",
    "room_rent_per_day": 9000,
    "diagnosis": "Rare Disease",
    "treatment": "Specialized Transplant Procedure",
    "num_previous_claims": 0,
    "days_since_last_claim": 1460,
    "pre_existing_condition": false,
    "duplicate_invoice": false,
    "is_accident": false
  }'
```

---

### 5. **Critical Investigation** ⛔
Expected: Critical Investigation Required, fraud_score > 0.7 + anomaly_flag = -1

```bash
curl -X POST "http://localhost:8000/submit-claim" \
  -H "Content-Type: application/json" \
  -d '{
    "claim_id": "CLM-CRITICAL-001",
    "claim_amount": 475000,
    "policy_start_date": "2024-05-01",
    "claim_date": "2024-05-10",
    "discharge_date": "2024-05-08",
    "claim_submission_date": "2024-06-01",
    "hospital_name": "Unknown Hospital",
    "room_rent_per_day": 15000,
    "diagnosis": "Multiple Conditions",
    "treatment": "Complex Multi-Organ Surgery",
    "num_previous_claims": 7,
    "days_since_last_claim": 5,
    "pre_existing_condition": true,
    "duplicate_invoice": true,
    "is_accident": false
  }'
```

---

### 6. **Rejected Claim** ❌
Expected: Rejected, coverage violations

```bash
curl -X POST "http://localhost:8000/submit-claim" \
  -H "Content-Type: application/json" \
  -d '{
    "claim_id": "CLM-REJECTED-001",
    "claim_amount": 550000,
    "policy_start_date": "2024-06-01",
    "claim_date": "2024-06-05",
    "discharge_date": "2024-06-03",
    "claim_submission_date": "2024-06-06",
    "hospital_name": "Apollo Hospitals",
    "room_rent_per_day": 4000,
    "diagnosis": "Emergency Surgery",
    "treatment": "Complex Procedure",
    "num_previous_claims": 0,
    "days_since_last_claim": 365,
    "pre_existing_condition": true,
    "duplicate_invoice": false,
    "is_accident": false
  }'
```

---

## 🎯 Quick Test Commands

### PowerShell Commands

```powershell
# 1. Start the API server
python app.py

# 2. In another terminal - Test Low Risk
Invoke-RestMethod -Uri "http://localhost:8000/submit-claim" `
  -Method Post `
  -ContentType "application/json" `
  -Body (Get-Content sample_claims/legitimate_claim.json)

# 3. Test using Python script
python test_claims_examples.py
```

---

## 📊 Expected Results Summary

| Scenario | Decision | Risk Level | Fraud Score | Anomaly Flag |
|----------|----------|------------|-------------|--------------|
| Low Risk | Approved | Low Risk | < 0.4 | 1 |
| Medium Risk | Approved | Medium Risk | 0.4-0.7 | 1 or -1 |
| High Risk | Manual Review | High Risk | > 0.7 | 1 |
| Anomalous | Approved | Medium (Anomalous) | < 0.4 | -1 |
| Critical | Manual Review | Critical | > 0.7 | -1 |
| Rejected | Rejected | N/A | Any | Any |

---

## 🔧 Python Testing Examples

### Test Single Claim
```python
from test_claims_examples import low_risk_claim, test_with_agent

# Test with agent
result = test_with_agent(low_risk_claim)
print(f"Decision: {result['decision']}")
print(f"Risk Level: {result['risk_level']}")
```

### Test All Claims
```python
from test_claims_examples import test_all_claims_with_agent

# Test all scenarios
results = test_all_claims_with_agent()
```

### Test via API
```python
from test_claims_examples import high_risk_claim, test_with_api

# Requires API server running
result = test_with_api(high_risk_claim)
```

---

## 📁 Files Created

- **test_claims_examples.py** - Interactive test utility with 8 scenarios
- **sample_claims/test_claims.json** - JSON file with all test claims
- **TEST_CLAIMS_GUIDE.md** - This guide

---

## 🚀 Quick Start

```powershell
# 1. Activate environment
.\virtual\Scripts\activate

# 2. Ensure models are trained
python models/train_fraud_model.py
python models/train_anomaly_model.py

# 3. Run interactive test
python test_claims_examples.py

# OR start API and test via HTTP
python app.py
# Then in another terminal:
python -c "from test_claims_examples import test_all_claims_with_api; test_all_claims_with_api()"
```

---

## 💡 Tips

1. **Low Risk Claims**: Normal medical history, network hospital, timely submission
2. **High Risk Claims**: Multiple red flags, suspicious patterns, late submission
3. **Anomalies**: Unusual but not necessarily fraudulent (rare conditions, first claim after years)
4. **Critical**: Combining both high fraud probability and anomalous pattern

Adjust claim parameters to test different scenarios!
