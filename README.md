# Health Insurance Claims Processing & Fraud Detection Agent 🏥

A complete AI-powered system for automated health insurance claims processing with ML-based fraud detection and RAG-powered explanations.

## 🌟 Features

- **Automated Claims Processing**: Complete workflow from submission to decision
- **Coverage Validation**: Rule-based validation against policy terms
- **Fraud Detection**: XGBoost ML model for fraud risk assessment
- **LangGraph Orchestration**: State-machine driven workflow management
- **RAG Explanations**: FAISS-based retrieval of relevant policy clauses
- **FastAPI Backend**: RESTful API for easy integration
- **Synthetic Data**: Realistic fraud dataset generator for training

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      FastAPI Backend                        │
│                        (app.py)                             │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                   LangGraph Agent                           │
│                    (src/agent.py)                           │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │  Coverage    │→ │  Payable     │→ │    Fraud     │    │
│  │  Validation  │  │  Amount      │  │  Evaluation  │    │
│  └──────────────┘  └──────────────┘  └──────────────┘    │
│         │                                      │            │
│         ▼                                      ▼            │
│  ┌──────────────┐                    ┌──────────────┐     │
│  │   Decision   │ ←─────────────────│ Explanation  │     │
│  │    Maker     │                    │   (RAG)      │     │
│  └──────────────┘                    └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

## 📂 Project Structure

```
Demo-Agent/
├── app.py                          # FastAPI application
├── requirements.txt                # Python dependencies
├── README.md                       # This file
│
├── config/
│   ├── policy.json                # Policy rules (JSON)
│   └── policy_clauses.txt         # Policy document (for RAG)
│
├── data/
│   ├── generate_fraud_dataset.py  # Synthetic data generator
│   └── fraud_dataset.csv          # Generated dataset (after running)
│
├── models/
│   ├── train_fraud_model.py       # XGBoost training script
│   ├── fraud_model.pkl            # Trained model (after training)
│   ├── fraud_model_features.pkl   # Feature metadata
│   └── policy_faiss.index         # FAISS vector index
│
├── src/
│   ├── __init__.py
│   ├── feature_engineering.py     # ML feature extraction
│   ├── coverage_validator.py      # Policy rule validation
│   ├── fraud_detector.py          # Fraud prediction
│   ├── rag_engine.py              # RAG implementation
│   └── agent.py                   # LangGraph workflow
│
└── sample_claims/
    ├── legitimate_claim.json      # Example legitimate claim
    ├── fraudulent_claim.json      # Example fraudulent claim
    └── rejected_claim.json        # Example rejected claim
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- pip

### Installation

1. **Clone or navigate to the project directory**

```bash
cd Demo-Agent
```

2. **Create virtual environment (recommended)**

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

### Setup Steps

**Step 1: Generate Synthetic Dataset**

```bash
cd data
python generate_fraud_dataset.py
cd ..
```

This creates `fraud_dataset.csv` with 5,000 synthetic claims.

**Step 2: Train Fraud Detection Model**

```bash
cd models
python train_fraud_model.py
cd ..
```

This trains an XGBoost classifier and saves:
- `fraud_model.pkl` - Trained model
- `fraud_model_features.pkl` - Feature metadata

Expected output:
- Accuracy: ~95%
- Precision: ~92%
- Recall: ~93%
- F1-Score: ~92%

**Step 3: Start FastAPI Server**

```bash
python app.py
```

Server starts on `http://localhost:8000`

## 📡 API Usage

### Interactive Documentation

Visit `http://localhost:8000/docs` for Swagger UI

### Submit a Claim

**Endpoint:** `POST /submit-claim`

**Example Request:**

```bash
curl -X POST "http://localhost:8000/submit-claim" \
  -H "Content-Type: application/json" \
  -d @sample_claims/legitimate_claim.json
```

**Example Response:**

```json
{
  "claim_id": "CLM-2024-001",
  "decision": "Approved",
  "payable_amount": 47500.00,
  "fraud_score": 0.2341,
  "risk_level": "Low Risk",
  "fraud_indicators": [],
  "coverage_issues": [],
  "explanation": "**Decision: Approved**\n\nThis claim has been approved for payment...",
  "payment_breakdown": {
    "original_claim_amount": 85000,
    "deductible": 25000,
    "co_payment_percentage": 10,
    "amount_after_deductible": 60000,
    "co_payment_amount": 6000,
    "final_payable_amount": 54000
  },
  "processed_at": "2024-02-11T10:30:45.123456"
}
```

### Test with Sample Claims

```bash
# Legitimate claim (should be approved)
curl -X POST "http://localhost:8000/submit-claim" \
  -H "Content-Type: application/json" \
  -d @sample_claims/legitimate_claim.json

# Fraudulent claim (should trigger manual review)
curl -X POST "http://localhost:8000/submit-claim" \
  -H "Content-Type: application/json" \
  -d @sample_claims/fraudulent_claim.json

# Rejected claim (waiting period violation)
curl -X POST "http://localhost:8000/submit-claim" \
  -H "Content-Type: application/json" \
  -d @sample_claims/rejected_claim.json
```

## 🧠 How It Works

### 1. Coverage Validation

Validates claims against policy rules:
- Coverage limits
- Waiting periods (30 days general, 730 days pre-existing)
- Treatment coverage
- Hospital blacklist
- Claim submission timeline (30 days)

### 2. Payable Amount Calculation

Applies financial rules:
- **Deductible**: ₹25,000 per claim
- **Co-payment**: 10% after deductible
- **Sub-limits**: Surgery-specific caps
- **Room rent**: Proportionate deduction if exceeded

### 3. Fraud Detection

ML model analyzes 15 features:
- Claim amount ratio
- Hospital risk score
- Waiting period violations
- Duplicate invoices
- Diagnosis-treatment mismatch
- Claim frequency patterns
- And more...

**Risk Classification:**
- `fraud_score > 0.7` → **High Risk** (Manual Review)
- `fraud_score 0.4-0.7` → **Medium Risk** (Approved with flag)
- `fraud_score < 0.4` → **Low Risk** (Approved)

### 4. LangGraph Workflow

State machine orchestration:

```
Start → Coverage Validation
         ↓ (if valid)
      Calculate Payable
         ↓
      Fraud Evaluation
         ↓
      Decision Making
         ↓
      Explanation (RAG)
         ↓
      End
```

### 5. RAG Explanations

- FAISS vector database of policy clauses
- Semantic search for relevant sections
- Context-aware explanations

## 📊 Model Performance

The XGBoost fraud detection model achieves:

| Metric    | Score  |
|-----------|--------|
| Accuracy  | ~95%   |
| Precision | ~92%   |
| Recall    | ~93%   |
| F1-Score  | ~92%   |
| ROC-AUC   | ~98%   |

**Top Features:**
1. Blacklisted hospital
2. Duplicate invoice flag
3. Claim amount ratio
4. Waiting period violation
5. Hospital risk score

## 🔧 Configuration

### Policy Configuration

Edit `config/policy.json` to customize:
- Coverage limits
- Deductible amounts
- Co-payment percentages
- Waiting periods
- Network hospitals
- Sub-limits

### Model Retraining

To retrain with custom data:

1. Modify `data/generate_fraud_dataset.py` with your logic
2. Generate new dataset
3. Retrain model: `python models/train_fraud_model.py`

## 🧪 Testing Components Individually

### Test Feature Engineering

```bash
cd src
python feature_engineering.py
```

### Test Coverage Validator

```bash
cd src
python coverage_validator.py
```

### Test Fraud Detector

```bash
cd src
python fraud_detector.py
```

### Test RAG Engine

```bash
cd src
python rag_engine.py
```

### Test Agent Workflow

```bash
cd src
python agent.py
```

## 📈 Sample Scenarios

### Scenario 1: Normal Approved Claim

- **Claim Amount**: ₹85,000
- **Hospital**: Apollo (Network)
- **Days since policy**: 165 days
- **Result**: Approved, ₹54,000 payable
- **Calculation**: 85,000 - 25,000 (deductible) = 60,000 - 6,000 (10% co-pay) = 54,000

### Scenario 2: High-Risk Fraud

- **Claim Amount**: ₹550,000 (exceeds coverage)
- **Hospital**: Quick Care Clinic (Blacklisted)
- **Duplicate Invoice**: Yes
- **Result**: Manual Review, ₹0 payable

### Scenario 3: Coverage Rejection

- **Pre-existing Condition**: Yes
- **Days since policy**: 15 days
- **Result**: Rejected (waiting period violation)

## 🛠️ Troubleshooting

### Error: "Fraud model not found"

**Solution**: Run the training script first

```bash
cd data && python generate_fraud_dataset.py && cd ..
cd models && python train_fraud_model.py && cd ..
```

### Error: "FAISS index not found"

**Solution**: The RAG engine will automatically create it on first run

### Error: "Module not found"

**Solution**: Ensure you're running from project root and virtual environment is activated

```bash
# Check current directory
pwd  # Should show .../Demo-Agent

# Activate venv if needed
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

## 🔒 Security Considerations

⚠️ **Note**: This is a demonstration project. For production use:

1. Add authentication (JWT, OAuth)
2. Implement rate limiting
3. Encrypt sensitive data
4. Add audit logging
5. Use secure model storage
6. Implement proper error handling
7. Add input validation and sanitization

## 📝 Future Enhancements

- [ ] Deep learning models (LSTM, Transformer)
- [ ] NLP for medical document extraction
- [ ] Real-time dashboard
- [ ] Claim history tracking
- [ ] Multi-tenancy support
- [ ] Advanced anomaly detection
- [ ] Integration with hospital APIs
- [ ] Mobile app

## 🤝 Contributing

This is a demo project. Feel free to extend and customize for your needs.

## 📄 License

MIT License - Feel free to use for educational and commercial purposes.

## 👨‍💻 Author

Built with ❤️ using:
- FastAPI
- XGBoost
- LangChain & LangGraph
- FAISS
- scikit-learn

---

**Need Help?** Check the `/docs` endpoint for interactive API documentation!
