"""
FastAPI Backend for Health Insurance Claims Processing and Fraud Detection
"""

from fastapi import FastAPI, HTTPException, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
import uvicorn

from src.agent import ClaimsAgent


# ========== Pydantic Models ==========

class ClaimRequest(BaseModel):
    """Request model for claim submission"""
    claim_id: str = Field(..., description="Unique claim identifier")
    claim_amount: float = Field(..., gt=0, description="Total claim amount")
    policy_start_date: str = Field(..., description="Policy start date (YYYY-MM-DD)")
    claim_date: str = Field(..., description="Date of claim (YYYY-MM-DD)")
    discharge_date: str = Field(..., description="Hospital discharge date (YYYY-MM-DD)")
    claim_submission_date: str = Field(..., description="Date of claim submission (YYYY-MM-DD)")
    hospital_name: str = Field(..., description="Name of hospital")
    room_rent_per_day: float = Field(0, description="Room rent per day")
    diagnosis: str = Field(..., description="Medical diagnosis")
    treatment: str = Field(..., description="Treatment provided")
    num_previous_claims: int = Field(0, ge=0, description="Number of previous claims")
    days_since_last_claim: int = Field(365, ge=0, description="Days since last claim")
    pre_existing_condition: bool = Field(False, description="Whether condition is pre-existing")
    duplicate_invoice: bool = Field(False, description="Duplicate invoice flag")
    is_accident: bool = Field(False, description="Whether claim is due to accident")
    
    class Config:
        schema_extra = {
            "example": {
                "claim_id": "CLM-2024-001",
                "claim_amount": 85000,
                "policy_start_date": "2024-01-01",
                "claim_date": "2024-06-15",
                "discharge_date": "2024-06-10",
                "claim_submission_date": "2024-06-20",
                "hospital_name": "Apollo Hospitals",
                "room_rent_per_day": 4000,
                "diagnosis": "Acute Appendicitis",
                "treatment": "Appendectomy Surgery",
                "num_previous_claims": 1,
                "days_since_last_claim": 120,
                "pre_existing_condition": False,
                "duplicate_invoice": False,
                "is_accident": False
            }
        }


class ClaimResponse(BaseModel):
    """Response model for claim processing result"""
    claim_id: str
    decision: str
    payable_amount: float
    fraud_score: float
    anomaly_flag: int
    anomaly_score: float
    risk_level: str
    fraud_indicators: List[str]
    coverage_issues: List[str]
    explanation: str
    payment_breakdown: Dict
    processed_at: str


class OCRClaimResponse(BaseModel):
    """Response model for OCR-based claim processing"""
    claim_id: str
    decision: str
    payable_amount: float
    fraud_score: float
    anomaly_flag: int
    anomaly_score: float
    risk_level: str
    fraud_indicators: List[str]
    coverage_issues: List[str]
    explanation: str
    payment_breakdown: Dict
    ocr_metadata: Dict
    extracted_claim: Dict
    processed_at: str


# ========== FastAPI Application ==========

app = FastAPI(
    title="Health Insurance Claims Processing API",
    description="AI-powered claims processing with fraud detection and RAG-based explanations",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the Claims Agent (lazy loading)
claims_agent = None


def get_claims_agent():
    """Lazy initialization of claims agent"""
    global claims_agent
    if claims_agent is None:
        print("Initializing Claims Agent...")
        claims_agent = ClaimsAgent()
    return claims_agent


# ========== API Endpoints ==========

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Health Insurance Claims Processing API",
        "version": "1.0.0",
        "endpoints": {
            "submit_claim": "/submit-claim (POST) - JSON claim submission",
            "submit_claim_ocr": "/submit-claim-ocr (POST) - Image-based OCR claim submission",
            "health": "/health (GET)",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "agent_initialized": claims_agent is not None
    }


@app.post("/submit-claim", response_model=ClaimResponse)
async def submit_claim(claim: ClaimRequest):
    """
    Submit a claim for processing
    
    The claim will go through:
    1. Coverage validation
    2. Payable amount calculation (deductible + co-payment)
    3. Fraud detection using XGBoost ML model
    4. Anomaly detection using IsolationForest
    5. Combined risk assessment
    6. Decision making
    7. Explanation generation using RAG
    
    Returns:
    - decision: Approved / Rejected / Manual Review
    - payable_amount: Final amount to be paid
    - fraud_score: Fraud probability (0-1)
    - anomaly_flag: -1 (anomaly) / 1 (normal) / 0 (not available)
    - anomaly_score: Lower scores indicate higher anomaly likelihood
    - risk_level: Low Risk / Medium Risk / High Risk / Critical Investigation Required
    - explanation: Detailed explanation with policy references
    """
    
    try:
        # Get claims agent
        agent = get_claims_agent()
        
        # Convert Pydantic model to dict
        claim_dict = claim.dict()
        
        # Process claim through agent
        result = agent.process_claim(claim_dict)
        
        # Add timestamp
        result['processed_at'] = datetime.now().isoformat()
        
        return ClaimResponse(**result)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing claim: {str(e)}"
        )


@app.post("/submit-claim-ocr", response_model=OCRClaimResponse)
async def submit_claim_with_ocr(
    claim_file: UploadFile = File(..., description="Claim document (image or PDF)"),
    invoice_file: Optional[UploadFile] = File(None, description="Hospital invoice (image or PDF, optional)"),
    policy_id: Optional[str] = Form(None, description="Policy ID (optional)"),
    ocr_method: str = Form("trocr", description="OCR method: trocr or easyocr")
):
    """
    Submit a claim from images or PDFs using OCR extraction
    
    Complete end-to-end pipeline:
    1. OCR Text Extraction - Extract text from uploaded images/PDFs using TR-OCR
    2. Text Parsing - Convert OCR text to structured claim JSON
    3. Coverage validation
    4. Payable amount calculation
    5. Fraud + Anomaly detection (ML models)
    6. Decision making
    7. Explanation generation with RAG
    
    Request:
    - claim_file: Required - Main claim document (image: JPG/PNG or PDF)
    - invoice_file: Optional - Hospital invoice/bill (image: JPG/PNG or PDF)
    - policy_id: Optional - Policy ID to use
    - ocr_method: trocr (default) or easyocr
    
    Returns:
    - Standard claim response fields
    - ocr_metadata: OCR extraction details (method, text length, validation)
    - extracted_claim: The structured claim JSON extracted from documents
    """
    
    try:
        # Get claims agent
        agent = get_claims_agent()
        
        # Detect file types
        claim_file_type = 'pdf' if claim_file.content_type == 'application/pdf' or claim_file.filename.lower().endswith('.pdf') else 'image'
        invoice_file_type = 'pdf' if invoice_file and (invoice_file.content_type == 'application/pdf' or invoice_file.filename.lower().endswith('.pdf')) else 'image'
        
        print(f"\n{'='*60}")
        print(f"📄 Received OCR Claim Submission")
        print(f"Policy ID: {policy_id or 'Auto-detect'}")
        print(f"Claim file: {claim_file.filename} (type: {claim_file_type})")
        print(f"Invoice file: {invoice_file.filename if invoice_file else 'None'} (type: {invoice_file_type if invoice_file else 'N/A'})")
        print(f"OCR method: {ocr_method}")
        print(f"{'='*60}\n")
        
        # Read file bytes
        claim_file_bytes = await claim_file.read()
        invoice_file_bytes = await invoice_file.read() if invoice_file else None
        
        # Process with OCR
        result = agent.process_claim_with_ocr(
            claim_file_bytes=claim_file_bytes,
            invoice_file_bytes=invoice_file_bytes,
            policy_id=policy_id,
            ocr_method=ocr_method,
            claim_file_type=claim_file_type,
            invoice_file_type=invoice_file_type
        )
        
        # Check for errors
        if 'error' in result:
            raise HTTPException(
                status_code=500,
                detail=result['error']
            )
        
        # Add timestamp
        result['processed_at'] = datetime.now().isoformat()
        
        return OCRClaimResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()  # Print full traceback to console
        raise HTTPException(
            status_code=500,
            detail=f"Error processing claim with OCR: {str(e)}"
        )


@app.get("/policy-info")
async def get_policy_info():
    """Get policy information"""
    import json
    
    try:
        with open('config/policy.json', 'r') as f:
            policy = json.load(f)
        return policy
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error loading policy: {str(e)}"
        )


@app.post("/batch-claims")
async def process_batch_claims(claims: List[ClaimRequest]):
    """
    Process multiple claims in batch
    """
    try:
        agent = get_claims_agent()
        
        results = []
        for claim in claims:
            claim_dict = claim.dict()
            result = agent.process_claim(claim_dict)
            result['processed_at'] = datetime.now().isoformat()
            results.append(result)
        
        return {
            "total_claims": len(results),
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing batch claims: {str(e)}"
        )


# ========== Startup Event ==========

@app.on_event("startup")
async def startup_event():
    """Initialize agent on startup"""
    print("="*60)
    print("Starting Health Insurance Claims Processing API")
    print("="*60)
    
    try:
        # Pre-load the agent
        get_claims_agent()
        print("✓ Claims Agent initialized successfully")
    except Exception as e:
        print(f"⚠ Warning: Could not initialize agent: {e}")
        print("Agent will be initialized on first request")
    
    print("="*60)
    print("API is ready to accept claims!")
    print("="*60)


# ========== Main ==========

if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
