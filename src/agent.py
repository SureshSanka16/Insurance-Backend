"""
LangGraph Agent for Claims Processing
Orchestrates the complete claims adjudication workflow
"""

from typing import Dict, TypedDict, Annotated, Union
from langgraph.graph import StateGraph, END
from src.coverage_validator import CoverageValidator
from src.fraud_detector import FraudDetector
from src.rag_engine import RAGEngine


# Define the state structure
class ClaimState(TypedDict):
    """State object passed through the graph"""
    claim: Dict
    is_covered: bool
    coverage_issues: list
    coverage_details: Dict
    payable_amount: float
    payment_breakdown: Dict
    fraud_score: float
    risk_level: str
    fraud_features: Dict
    fraud_indicators: list
    anomaly_flag: int
    anomaly_score: float
    decision: str
    explanation: str
    final_response: Dict


class ClaimsAgent:
    """
    LangGraph-based claims processing agent
    
    Workflow:
    1. Coverage Validation
    2. Payable Amount Calculation
    3. Fraud & Anomaly Evaluation
    4. Decision Making
    5. Explanation Generation
    """
    
    def __init__(self, policy_path: str = 'config/policy.json',
                 model_path: str = 'models/fraud_model.pkl',
                 anomaly_model_path: str = 'models/anomaly_model.pkl',
                 policy_doc_path: str = 'config/policy_clauses.txt'):
        """
        Initialize the claims agent with all required components
        """
        print("Initializing Claims Agent...")
        
        # Initialize components
        self.coverage_validator = CoverageValidator(policy_path)
        self.fraud_detector = FraudDetector(model_path, anomaly_model_path, policy_path)
        self.rag_engine = RAGEngine(policy_doc_path)
        
        # Build the workflow graph
        self.graph = self._build_graph()
        
        print("✓ Claims Agent initialized successfully")
    
    def _build_graph(self) -> StateGraph:
        """
        Build the LangGraph workflow
        """
        # Create workflow graph
        workflow = StateGraph(ClaimState)
        
        # Add nodes
        workflow.add_node("coverage_validation", self.coverage_validation_node)
        workflow.add_node("calculate_payable", self.calculate_payable_node)
        workflow.add_node("fraud_evaluation", self.fraud_evaluation_node)
        workflow.add_node("decision", self.decision_node)
        workflow.add_node("explanation", self.explanation_node)
        
        # Define edges (workflow flow)
        workflow.set_entry_point("coverage_validation")
        
        # After coverage validation, decide next step
        workflow.add_conditional_edges(
            "coverage_validation",
            self.route_after_coverage,
            {
                "calculate_payable": "calculate_payable",
                "reject": "explanation"  # Skip to explanation if rejected
            }
        )
        
        # After calculation, go to fraud evaluation
        workflow.add_edge("calculate_payable", "fraud_evaluation")
        
        # After fraud evaluation, make decision
        workflow.add_edge("fraud_evaluation", "decision")
        
        # After decision, generate explanation
        workflow.add_edge("decision", "explanation")
        
        # Explanation is the final node
        workflow.add_edge("explanation", END)
        
        return workflow.compile()
    
    # ========== NODE FUNCTIONS ==========
    
    def coverage_validation_node(self, state: ClaimState) -> ClaimState:
        """
        Node 1: Validate coverage based on policy rules
        """
        claim = state['claim']
        
        is_covered, coverage_issues, coverage_details = \
            self.coverage_validator.validate_coverage(claim)
        
        state['is_covered'] = is_covered
        state['coverage_issues'] = coverage_issues
        state['coverage_details'] = coverage_details
        
        if not is_covered:
            state['decision'] = "Rejected"
            state['payable_amount'] = 0
        
        return state
    
    def calculate_payable_node(self, state: ClaimState) -> ClaimState:
        """
        Node 2: Calculate payable amount with deductible and co-payment
        """
        claim = state['claim']
        
        payable_amount, payment_breakdown = \
            self.coverage_validator.calculate_payable_amount(claim)
        
        state['payable_amount'] = round(payable_amount, 2)
        state['payment_breakdown'] = payment_breakdown
        
        return state
    
    def fraud_evaluation_node(self, state: ClaimState) -> ClaimState:
        """
        Node 3: Evaluate fraud risk and anomaly detection using ML models
        """
        claim = state['claim']
        
        fraud_score, risk_level, fraud_features, anomaly_flag, anomaly_score = \
            self.fraud_detector.predict_fraud(claim)
        
        fraud_indicators = self.fraud_detector.get_fraud_indicators(fraud_features, anomaly_flag)
        
        state['fraud_score'] = round(fraud_score, 4)
        state['risk_level'] = risk_level
        state['fraud_features'] = fraud_features
        state['fraud_indicators'] = fraud_indicators
        state['anomaly_flag'] = anomaly_flag
        state['anomaly_score'] = round(anomaly_score, 4)
        
        return state
    
    def decision_node(self, state: ClaimState) -> ClaimState:
        """
        Node 4: Make final decision based on combined fraud and anomaly risk
        
        Rules:
        - "Critical Investigation Required" → Manual Review (both high fraud + anomaly)
        - fraud_score > 0.7 or risk_level contains "High" → Manual Review
        - "Medium Risk (Anomalous Pattern Detected)" → Approve with flag
        - fraud_score 0.4-0.7 → Approve with Medium Risk flag
        - fraud_score < 0.4 → Approve
        
        Coverage violations always override and reject the claim.
        """
        fraud_score = state['fraud_score']
        risk_level = state['risk_level']
        
        # Critical case or High Risk → Manual Review
        if "Critical" in risk_level or "High Risk" in risk_level:
            state['decision'] = "Manual Review"
            # Don't pay automatically for manual review
            state['payable_amount'] = 0
        else:
            state['decision'] = "Approved"
            # Payable amount already calculated
        
        return state
    
    def explanation_node(self, state: ClaimState) -> ClaimState:
        """
        Node 5: Generate explanation using RAG
        """
        claim = state['claim']
        decision = state['decision']
        fraud_score = state.get('fraud_score', 0)
        coverage_issues = state.get('coverage_issues', [])
        
        explanation = self.rag_engine.generate_explanation(
            claim, decision, fraud_score, coverage_issues
        )
        
        state['explanation'] = explanation
        
        # Build final response with anomaly information
        state['final_response'] = {
            "claim_id": claim.get('claim_id'),
            "decision": decision,
            "payable_amount": state.get('payable_amount', 0),
            "fraud_score": state.get('fraud_score', 0),
            "anomaly_flag": state.get('anomaly_flag', 0),
            "anomaly_score": state.get('anomaly_score', 0.0),
            "risk_level": state.get('risk_level', 'Unknown'),
            "fraud_indicators": state.get('fraud_indicators', []),
            "coverage_issues": coverage_issues,
            "explanation": explanation,
            "payment_breakdown": state.get('payment_breakdown', {})
        }
        
        return state
    
    # ========== ROUTING FUNCTIONS ==========
    
    def route_after_coverage(self, state: ClaimState) -> str:
        """
        Route after coverage validation
        """
        if state['is_covered']:
            return "calculate_payable"
        else:
            return "reject"
    
    # ========== MAIN PROCESSING FUNCTION ==========
    
    def process_claim(self, claim: Dict) -> Dict:
        """
        Process a claim through the complete workflow
        
        Args:
            claim: Claim JSON object
            
        Returns:
            Final response with decision and explanation
        """
        # Initialize state
        initial_state = ClaimState(
            claim=claim,
            is_covered=False,
            coverage_issues=[],
            coverage_details={},
            payable_amount=0,
            payment_breakdown={},
            fraud_score=0.0,
            risk_level="Unknown",
            fraud_features={},
            fraud_indicators=[],
            anomaly_flag=0,
            anomaly_score=0.0,
            decision="",
            explanation="",
            final_response={}
        )
        
        # Run through the graph
        final_state = self.graph.invoke(initial_state)
        
        return final_state['final_response']
    
    def process_claim_with_ocr(self, 
                                claim_image_path: str = None,
                                invoice_image_path: str = None,
                                claim_image_bytes: bytes = None,
                                invoice_image_bytes: bytes = None,
                                claim_file_bytes: bytes = None,
                                invoice_file_bytes: bytes = None,
                                claim_file_type: str = "image",
                                invoice_file_type: str = "image",
                                policy_id: str = None,
                                ocr_method: str = "trocr") -> Dict:
        """
        Process claim from images or PDFs using OCR extraction
        
        Args:
            claim_image_path: Path to claim form image
            invoice_image_path: Path to invoice image (optional)
            claim_image_bytes: Claim form as bytes (for API uploads)
            invoice_image_bytes: Invoice as bytes (for API uploads)
            claim_file_bytes: Claim file as bytes (images or PDFs)
            invoice_file_bytes: Invoice file as bytes (images or PDFs)
            claim_file_type: "image" or "pdf"
            invoice_file_type: "image" or "pdf"
            policy_id: Policy ID to use
            ocr_method: "trocr" or "easyocr"
            
        Returns:
            Complete processing result with OCR metadata
        """
        try:
            from ocr.trocr_extractor import get_ocr_extractor
            from ocr.text_parser import ClaimTextParser
        except ImportError:
            return {
                "error": "OCR components not available",
                "message": "Install required packages: transformers, torch, pillow"
            }
        
        print("\n" + "="*70)
        print("AGENT: PROCESSING CLAIM WITH OCR")
        print("="*70)
        
        # Initialize OCR components
        try:
            ocr_extractor = get_ocr_extractor(ocr_method)
            text_parser = ClaimTextParser()
        except Exception as e:
            return {
                "error": f"OCR initialization failed: {e}"
            }
        
        # Step 1: Extract text from images/PDFs
        print("\n📷 Extracting text from documents...")
        all_text = ""
        
        try:
            # Support both old (claim_image_bytes) and new (claim_file_bytes) parameters
            claim_bytes = claim_file_bytes or claim_image_bytes
            invoice_bytes = invoice_file_bytes or invoice_image_bytes
            
            if claim_bytes:
                # Process from bytes (API upload)
                claim_text = ocr_extractor.extract_text_from_bytes(claim_bytes, file_type=claim_file_type)
                all_text += claim_text or ""
                
                if invoice_bytes:
                    invoice_text = ocr_extractor.extract_text_from_bytes(invoice_bytes, file_type=invoice_file_type)
                    all_text += "\n\n" + (invoice_text or "")
            
            elif claim_image_path:
                # Process from file paths
                if claim_file_type == 'pdf' or claim_image_path.lower().endswith('.pdf'):
                    claim_text = ocr_extractor.extract_text_from_pdf(claim_image_path)
                else:
                    claim_text = ocr_extractor.extract_text_from_image(claim_image_path)
                all_text += claim_text or ""
                
                if invoice_image_path:
                    if invoice_file_type == 'pdf' or invoice_image_path.lower().endswith('.pdf'):
                        invoice_text = ocr_extractor.extract_text_from_pdf(invoice_image_path)
                    else:
                        invoice_text = ocr_extractor.extract_text_from_image(invoice_image_path)
                    all_text += "\n\n" + (invoice_text or "")
            
            else:
                return {"error": "No file source provided"}
            
            print(f"✓ Extracted {len(all_text)} characters")
        
        except Exception as e:
            return {"error": f"OCR extraction failed: {e}"}
        
        # Step 2: Parse text to structured claim JSON
        print("\n📋 Parsing text to structured claim...")
        claim_json = text_parser.parse_text_to_claim(all_text, policy_id=policy_id)
        is_valid, missing_fields = text_parser.validate_extracted_claim(claim_json)
        
        if not is_valid:
            print(f"⚠ Warning: Missing fields: {', '.join(missing_fields)}")
        
        # Step 3: Process through agent workflow
        print("\n🤖 Processing through agent workflow...")
        result = self.process_claim(claim_json)
        
        # Add OCR metadata
        result['ocr_metadata'] = {
            'extraction_method': ocr_method,
            'text_length': len(all_text),
            'fields_extracted': list(claim_json.keys()),
            'validation_passed': is_valid,
            'missing_fields': missing_fields
        }
        result['extracted_claim'] = claim_json
        
        print("\n✓ Processing complete")
        
        return result


if __name__ == "__main__":
    # Test the agent
    
    test_claim = {
        "claim_id": "CLM-TEST-001",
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
    
    try:
        # Initialize agent
        agent = ClaimsAgent(
            '../config/policy.json',
            '../models/fraud_model.pkl',
            '../models/anomaly_model.pkl',
            '../config/policy_clauses.txt'
        )
        
        print("\n" + "="*60)
        print("Processing Claim...")
        print("="*60)
        
        # Process claim
        result = agent.process_claim(test_claim)
        
        # Display result
        print("\n" + "="*60)
        print("CLAIM PROCESSING RESULT")
        print("="*60)
        
        print(f"\nClaim ID: {result['claim_id']}")
        print(f"Decision: {result['decision']}")
        print(f"Payable Amount: ₹{result['payable_amount']:,.2f}")
        print(f"Fraud Score: {result['fraud_score']:.4f}")
        print(f"Anomaly Flag: {result.get('anomaly_flag', 0)} (-1=anomaly, 1=normal)")
        print(f"Anomaly Score: {result.get('anomaly_score', 0.0):.4f}")
        print(f"Risk Level: {result['risk_level']}")
        
        if result['fraud_indicators']:
            print(f"\nRisk Indicators:")
            for indicator in result['fraud_indicators']:
                print(f"  ⚠ {indicator}")
        
        if result['coverage_issues']:
            print(f"\nCoverage Issues:")
            for issue in result['coverage_issues']:
                print(f"  ✗ {issue}")
        
        print(f"\n{result['explanation']}")
        
    except Exception as e:
        print(f"\nError: {e}")
        print("\nPlease ensure you have completed the setup:")
        print("1. Generated dataset: python data/generate_fraud_dataset.py")
        print("2. Trained fraud model: python models/train_fraud_model.py")
        print("3. Trained anomaly model: python models/train_anomaly_model.py")
