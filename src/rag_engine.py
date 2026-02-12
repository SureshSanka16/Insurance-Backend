"""
RAG (Retrieval Augmented Generation) Engine
Uses FAISS to retrieve relevant policy clauses for explanation
"""

import os
from typing import List, Dict
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss


class RAGEngine:
    """
    Retrieval Augmented Generation for policy clause retrieval
    """
    
    def __init__(self, policy_doc_path: str = 'config/policy_clauses.txt',
                 index_path: str = 'models/policy_faiss.index'):
        """
        Initialize RAG engine with policy document
        """
        self.policy_doc_path = policy_doc_path
        self.index_path = index_path
        self.chunks = []
        
        # Load embedding model
        print("Loading embedding model...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Load or create FAISS index
        if os.path.exists(index_path):
            self.load_index()
        else:
            self.create_index()
    
    def create_index(self):
        """
        Create FAISS index from policy document
        """
        print("Creating FAISS index from policy document...")
        
        # Load policy document
        with open(self.policy_doc_path, 'r', encoding='utf-8') as f:
            policy_text = f.read()
        
        # Chunk the document
        self.chunks = self._chunk_document(policy_text)
        print(f"Created {len(self.chunks)} chunks")
        
        # Generate embeddings
        print("Generating embeddings...")
        embeddings = self.embedding_model.encode(self.chunks, show_progress_bar=True)
        embeddings = np.array(embeddings).astype('float32')
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)
        
        # Create FAISS index
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
        self.index.add(embeddings)
        
        # Save index
        faiss.write_index(self.index, self.index_path)
        print(f"✓ FAISS index created and saved to {self.index_path}")
    
    def load_index(self):
        """
        Load existing FAISS index
        """
        print("Loading existing FAISS index...")
        self.index = faiss.read_index(self.index_path)
        
        # Load chunks
        with open(self.policy_doc_path, 'r', encoding='utf-8') as f:
            policy_text = f.read()
        self.chunks = self._chunk_document(policy_text)
        
        print("✓ FAISS index loaded successfully")
    
    def _chunk_document(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """
        Split document into overlapping chunks
        """
        # Split by sections first (double newlines)
        sections = text.split('\n\n')
        
        chunks = []
        current_chunk = ""
        
        for section in sections:
            section = section.strip()
            if not section:
                continue
            
            # If section is small enough, add as chunk
            if len(section) <= chunk_size:
                if current_chunk:
                    chunks.append(current_chunk)
                    current_chunk = ""
                chunks.append(section)
            else:
                # Split large sections
                words = section.split()
                for i in range(0, len(words), chunk_size // 10):  # Approximate word count
                    chunk = ' '.join(words[i:i + chunk_size // 10])
                    if chunk:
                        chunks.append(chunk)
        
        if current_chunk:
            chunks.append(current_chunk)
        
        return chunks
    
    def retrieve_relevant_clauses(self, query: str, top_k: int = 3) -> List[str]:
        """
        Retrieve most relevant policy clauses for a query
        
        Args:
            query: Search query
            top_k: Number of top results to return
            
        Returns:
            List of relevant policy clauses
        """
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query])
        query_embedding = np.array(query_embedding).astype('float32')
        faiss.normalize_L2(query_embedding)
        
        # Search in FAISS index
        distances, indices = self.index.search(query_embedding, top_k)
        
        # Retrieve chunks
        relevant_clauses = []
        for idx in indices[0]:
            if idx < len(self.chunks):
                relevant_clauses.append(self.chunks[idx])
        
        return relevant_clauses
    
    def generate_explanation(self, claim: Dict, decision: str, fraud_score: float,
                           coverage_issues: List[str] = None) -> str:
        """
        Generate explanation using retrieved policy clauses
        
        Args:
            claim: Claim data
            decision: Decision made (Approved/Rejected/Manual Review)
            fraud_score: Fraud score
            coverage_issues: List of coverage validation issues
            
        Returns:
            Detailed explanation with policy references
        """
        
        explanation_parts = []
        
        # Build query based on decision and issues
        if decision == "Rejected":
            if coverage_issues:
                query = " ".join(coverage_issues)
            else:
                query = "claim rejection coverage exclusion"
        elif decision == "Manual Review":
            query = "fraud detection suspicious claim investigation"
        else:
            query = "claim approval coverage deductible co-payment"
        
        # Retrieve relevant clauses
        relevant_clauses = self.retrieve_relevant_clauses(query, top_k=2)
        
        # Build explanation
        explanation_parts.append(f"**Decision: {decision}**\n")
        
        if decision == "Rejected":
            explanation_parts.append("This claim has been rejected due to the following reasons:\n")
            if coverage_issues:
                for issue in coverage_issues:
                    explanation_parts.append(f"- {issue}\n")
        
        elif decision == "Manual Review":
            explanation_parts.append(
                f"This claim has been flagged for manual review due to a high fraud risk score ({fraud_score:.2%}).\n"
            )
        
        else:  # Approved
            explanation_parts.append("This claim has been approved for payment.\n")
        
        # Add policy references
        if relevant_clauses:
            explanation_parts.append("\n**Relevant Policy Clauses:**\n")
            for i, clause in enumerate(relevant_clauses, 1):
                # Truncate long clauses
                clause_text = clause[:300] + "..." if len(clause) > 300 else clause
                explanation_parts.append(f"\n{i}. {clause_text}\n")
        
        return "".join(explanation_parts)


if __name__ == "__main__":
    # Test RAG engine
    
    rag = RAGEngine('../config/policy_clauses.txt', '../models/policy_faiss.index')
    
    # Test queries
    test_queries = [
        "waiting period conditions",
        "deductible and co-payment",
        "room rent limits",
        "fraud detection and investigation"
    ]
    
    print("\n" + "="*60)
    print("RAG Engine Test - Retrieving Relevant Clauses")
    print("="*60)
    
    for query in test_queries:
        print(f"\nQuery: '{query}'")
        print("-"*60)
        
        clauses = rag.retrieve_relevant_clauses(query, top_k=2)
        
        for i, clause in enumerate(clauses, 1):
            # Show first 200 characters
            preview = clause[:200] + "..." if len(clause) > 200 else clause
            print(f"\n{i}. {preview}")
        
        print()
    
    # Test explanation generation
    print("\n" + "="*60)
    print("Explanation Generation Test")
    print("="*60)
    
    test_claim = {
        "claim_id": "CLM-001",
        "claim_amount": 85000
    }
    
    explanation = rag.generate_explanation(
        test_claim,
        decision="Approved",
        fraud_score=0.25,
        coverage_issues=None
    )
    
    print(explanation)
