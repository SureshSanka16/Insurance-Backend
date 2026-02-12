# FastAPI Testing Examples - Copy & Paste Ready

Visit: **http://localhost:8000/docs** and paste these into the `/submit-claim` endpoint

---

## 🟢 Example 1: Low Risk - Clean Claim (Will Approve)

```json
{
  "claim_id": "CLM-TEST-001",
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
}
```

**Expected Result:**
- Decision: Approved
- Risk Level: Low Risk
- Fraud Score: ~0.01-0.15 (1-15%)
- Payable: ~₹14,000 (after deductible + co-payment)

---

## 🟡 Example 2: Medium Risk - Some Red Flags

```json
{
  "claim_id": "CLM-TEST-002",
  "claim_amount": 150000,
  "policy_start_date": "2023-06-01",
  "claim_date": "2024-06-15",
  "discharge_date": "2024-06-10",
  "claim_submission_date": "2024-06-28",
  "hospital_name": "City Hospital",
  "room_rent_per_day": 7000,
  "diagnosis": "Cardiac Issue",
  "treatment": "Cardiac Surgery",
  "num_previous_claims": 4,
  "days_since_last_claim": 45,
  "pre_existing_condition": false,
  "duplicate_invoice": false,
  "is_accident": false
}
```

**Expected Result:**
- Decision: Approved (with monitoring)
- Risk Level: Medium Risk
- Fraud Score: ~0.4-0.6 (40-60%)
- Indicators: Late submission, high room rent, non-network hospital

---

## 🔴 Example 3: High Risk - Multiple Red Flags (Manual Review)

```json
{
  "claim_id": "CLM-TEST-003",
  "claim_amount": 380000,
  "policy_start_date": "2024-01-01",
  "claim_date": "2024-02-05",
  "discharge_date": "2024-02-01",
  "claim_submission_date": "2024-02-20",
  "hospital_name": "Unknown Clinic",
  "room_rent_per_day": 12000,
  "diagnosis": "Complex Surgery",
  "treatment": "Multiple Procedures",
  "num_previous_claims": 6,
  "days_since_last_claim": 12,
  "pre_existing_condition": true,
  "duplicate_invoice": true,
  "is_accident": false
}
```

**Expected Result:**
- Decision: Manual Review
- Risk Level: High Risk
- Fraud Score: >0.7 (>70%)
- Payable: ₹0 (requires review)
- Indicators: Duplicate invoice, early claim, rapid claims, blacklisted patterns

---

## ⚠️ Example 4: Anomalous Pattern (After Training Anomaly Model)

```json
{
  "claim_id": "CLM-TEST-004",
  "claim_amount": 320000,
  "policy_start_date": "2020-01-01",
  "claim_date": "2024-06-15",
  "discharge_date": "2024-06-10",
  "claim_submission_date": "2024-06-16",
  "hospital_name": "Specialty Hospital",
  "room_rent_per_day": 8500,
  "diagnosis": "Rare Disease Treatment",
  "treatment": "Specialized Organ Procedure",
  "num_previous_claims": 0,
  "days_since_last_claim": 1460,
  "pre_existing_condition": false,
  "duplicate_invoice": false,
  "is_accident": false
}
```

**Expected Result:**
- Decision: Approved or Review
- Risk Level: Medium Risk (Anomalous Pattern Detected)
- Fraud Score: <0.4 (low)
- Anomaly Flag: -1 (if model trained)
- Note: First claim in 4 years, unusual but may be legitimate

---

## 🚫 Example 5: Rejected - Coverage Violation

```json
{
  "claim_id": "CLM-TEST-005",
  "claim_amount": 550000,
  "policy_start_date": "2024-06-01",
  "claim_date": "2024-06-08",
  "discharge_date": "2024-06-05",
  "claim_submission_date": "2024-06-09",
  "hospital_name": "Apollo Hospitals",
  "room_rent_per_day": 4500,
  "diagnosis": "Emergency Surgery",
  "treatment": "Complex Procedure",
  "num_previous_claims": 0,
  "days_since_last_claim": 365,
  "pre_existing_condition": true,
  "duplicate_invoice": false,
  "is_accident": false
}
```

**Expected Result:**
- Decision: Rejected
- Coverage Issues: 
  - Exceeds coverage limit (₹5,50,000 > ₹5,00,000)
  - Waiting period violation (only 7 days, needs 30)
  - Pre-existing condition waiting period (needs 730 days)
- Payable: ₹0

---

## 🚑 Example 6: Accident Claim - Network Hospital

```json
{
  "claim_id": "CLM-TEST-006",
  "claim_amount": 85000,
  "policy_start_date": "2023-03-01",
  "claim_date": "2024-06-15",
  "discharge_date": "2024-06-12",
  "claim_submission_date": "2024-06-18",
  "hospital_name": "Fortis Healthcare",
  "room_rent_per_day": 4200,
  "diagnosis": "Multiple Fractures",
  "treatment": "Orthopedic Surgery",
  "num_previous_claims": 1,
  "days_since_last_claim": 250,
  "pre_existing_condition": false,
  "duplicate_invoice": false,
  "is_accident": true
}
```

**Expected Result:**
- Decision: Approved
- Risk Level: Low Risk
- Fraud Score: Low
- Payable: ~₹54,000

---

## 💰 Example 7: High Amount - Network Hospital (Should Approve)

```json
{
  "claim_id": "CLM-TEST-007",
  "claim_amount": 280000,
  "policy_start_date": "2022-01-01",
  "claim_date": "2024-06-15",
  "discharge_date": "2024-06-10",
  "claim_submission_date": "2024-06-17",
  "hospital_name": "Medanta",
  "room_rent_per_day": 4800,
  "diagnosis": "Cardiac Valve Replacement",
  "treatment": "Cardiac Surgery",
  "num_previous_claims": 2,
  "days_since_last_claim": 365,
  "pre_existing_condition": false,
  "duplicate_invoice": false,
  "is_accident": false
}
```

**Expected Result:**
- Decision: Approved
- Risk Level: Low-Medium Risk
- Payable: ~₹229,500 (after ₹25K deductible + 10% co-payment)

---

## 🏥 Example 8: Quick Claim After Policy Start (Should Flag)

```json
{
  "claim_id": "CLM-TEST-008",
  "claim_amount": 125000,
  "policy_start_date": "2024-05-20",
  "claim_date": "2024-06-10",
  "discharge_date": "2024-06-07",
  "claim_submission_date": "2024-06-12",
  "hospital_name": "Apollo Hospitals",
  "room_rent_per_day": 5000,
  "diagnosis": "Appendectomy",
  "treatment": "Emergency Surgery",
  "num_previous_claims": 0,
  "days_since_last_claim": 365,
  "pre_existing_condition": false,
  "duplicate_invoice": false,
  "is_accident": false
}
```

**Expected Result:**
- Decision: Approved (within waiting period)
- Risk Level: Low-Medium Risk
- Indicators: Claim filed 21 days after policy start

---

## 🔄 Example 9: Frequent Claimant

```json
{
  "claim_id": "CLM-TEST-009",
  "claim_amount": 55000,
  "policy_start_date": "2022-01-01",
  "claim_date": "2024-06-15",
  "discharge_date": "2024-06-12",
  "claim_submission_date": "2024-06-16",
  "hospital_name": "Max Healthcare",
  "room_rent_per_day": 3800,
  "diagnosis": "Minor Procedure",
  "treatment": "Day Care Surgery",
  "num_previous_claims": 9,
  "days_since_last_claim": 25,
  "pre_existing_condition": false,
  "duplicate_invoice": false,
  "is_accident": false
}
```

**Expected Result:**
- Decision: Approved or Medium Risk
- Risk Level: Medium Risk
- Indicators: High claim frequency, rapid claims

---

## ⚡ Example 10: Critical - Worst Case Scenario

```json
{
  "claim_id": "CLM-TEST-010",
  "claim_amount": 490000,
  "policy_start_date": "2024-05-01",
  "claim_date": "2024-05-12",
  "discharge_date": "2024-05-10",
  "claim_submission_date": "2024-06-05",
  "hospital_name": "Unknown Hospital",
  "room_rent_per_day": 15000,
  "diagnosis": "Multiple Complex Conditions",
  "treatment": "Multi-Organ Surgery",
  "num_previous_claims": 8,
  "days_since_last_claim": 3,
  "pre_existing_condition": true,
  "duplicate_invoice": true,
  "is_accident": false
}
```

**Expected Result:**
- Decision: Manual Review
- Risk Level: Critical Investigation Required (if anomaly model trained)
- Fraud Score: >0.7
- Anomaly Flag: -1
- Payable: ₹0 (requires investigation)

---

## 🎯 How to Test in FastAPI Docs

1. **Start the server:**
   ```powershell
   python app.py
   ```

2. **Open browser:**
   ```
   http://localhost:8000/docs
   ```

3. **Test an endpoint:**
   - Click on `/submit-claim` endpoint
   - Click "Try it out"
   - **Paste any example above** into the Request body
   - Click "Execute"
   - View the response below

4. **Compare results** with the expected outcomes listed above

---

## 📊 Quick Reference

| Example | Risk Level | Decision | Key Features |
|---------|-----------|----------|--------------|
| 1 | Low | Approved | Clean claim, network hospital |
| 2 | Medium | Approved | Some red flags |
| 3 | High | Manual Review | Multiple red flags |
| 4 | Anomalous | Review | Unusual pattern |
| 5 | N/A | Rejected | Coverage violation |
| 6 | Low | Approved | Accident claim |
| 7 | Low-Medium | Approved | High amount, legitimate |
| 8 | Low-Medium | Approved | Quick claim |
| 9 | Medium | Approved | Frequent claimant |
| 10 | Critical | Manual Review | Worst case |

---

## 💡 Tips

- **Copy the entire JSON block** (including braces)
- Paste directly into the request body in Swagger UI
- You can modify values to see how the system responds
- Try changing `claim_amount`, `num_previous_claims`, or `duplicate_invoice` to see different results

Enjoy testing! 🚀
