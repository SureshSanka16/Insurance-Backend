"""
Coverage Validation Module
Validates claims against policy rules and coverage limits
"""

import json
from typing import Dict, Tuple, List
from datetime import datetime


class CoverageValidator:
    """
    Validates claim coverage based on policy rules
    """
    
    def __init__(self, policy_path: str = 'config/policy.json'):
        """Initialize with policy data"""
        with open(policy_path, 'r') as f:
            self.policy = json.load(f)
    
    def validate_coverage(self, claim: Dict) -> Tuple[bool, List[str], Dict]:
        """
        Validate if claim is covered under policy
        
        Returns:
            (is_covered, rejection_reasons, validation_details)
        """
        
        rejection_reasons = []
        validation_details = {}
        
        # 1. Check coverage limit
        claim_amount = claim.get('claim_amount', 0)
        if claim_amount > self.policy['coverage_limit']:
            rejection_reasons.append(
                f"Claim amount (₹{claim_amount}) exceeds coverage limit (₹{self.policy['coverage_limit']})"
            )
        
        validation_details['coverage_limit'] = self.policy['coverage_limit']
        validation_details['claim_amount'] = claim_amount
        
        # 2. Check waiting period
        days_since_policy_start = self._calculate_days_since_policy(
            claim.get('policy_start_date'),
            claim.get('claim_date')
        )
        
        if days_since_policy_start < self.policy['waiting_period_days']:
            if not claim.get('is_accident', False):  # Accidents are exempt
                rejection_reasons.append(
                    f"Claim within waiting period ({days_since_policy_start} days, required: {self.policy['waiting_period_days']} days)"
                )
        
        validation_details['days_since_policy_start'] = days_since_policy_start
        validation_details['waiting_period'] = self.policy['waiting_period_days']
        
        # 3. Check pre-existing condition waiting period
        if claim.get('pre_existing_condition', False):
            if days_since_policy_start < self.policy['pre_existing_waiting_period_days']:
                rejection_reasons.append(
                    f"Pre-existing condition within waiting period (required: {self.policy['pre_existing_waiting_period_days']} days)"
                )
        
        # 4. Check if treatment is covered
        treatment = claim.get('treatment', '')
        if treatment and not self._is_treatment_covered(treatment):
            rejection_reasons.append(f"Treatment '{treatment}' is not covered under policy")
        
        # 5. Check if treatment is excluded
        if self._is_treatment_excluded(treatment):
            rejection_reasons.append(f"Treatment '{treatment}' is explicitly excluded")
        
        # 6. Check blacklisted hospital
        hospital = claim.get('hospital_name', '')
        if hospital in self.policy.get('blacklisted_hospitals', []):
            rejection_reasons.append(f"Hospital '{hospital}' is blacklisted")
        
        validation_details['hospital'] = hospital
        validation_details['is_network_hospital'] = hospital in self.policy.get('network_hospitals', [])
        
        # 7. Check claim submission timeline
        submission_days = self._calculate_submission_days(
            claim.get('discharge_date'),
            claim.get('claim_submission_date')
        )
        
        if submission_days > self.policy['claim_submission_days_limit']:
            rejection_reasons.append(
                f"Claim submitted late ({submission_days} days after discharge, limit: {self.policy['claim_submission_days_limit']} days)"
            )
        
        validation_details['submission_days'] = submission_days
        
        is_covered = len(rejection_reasons) == 0
        
        return is_covered, rejection_reasons, validation_details
    
    def calculate_payable_amount(self, claim: Dict) -> Tuple[float, Dict]:
        """
        Calculate payable amount after applying deductible, co-payment, and sub-limits
        
        Returns:
            (payable_amount, calculation_breakdown)
        """
        
        claim_amount = claim.get('claim_amount', 0)
        breakdown = {
            'original_claim_amount': claim_amount,
            'deductible': self.policy['deductible'],
            'co_payment_percentage': self.policy['co_payment_percentage'],
            'sub_limit_applied': False,
            'sub_limit_amount': 0
        }
        
        # Apply sub-limits if applicable
        treatment = claim.get('treatment') or ''
        treatment = treatment.lower() if treatment else ''
        sub_limits = self.policy.get('sub_limits', {})
        
        for treatment_key, limit in sub_limits.items():
            if treatment_key.replace('_', ' ') in treatment:
                if claim_amount > limit:
                    breakdown['sub_limit_applied'] = True
                    breakdown['sub_limit_amount'] = limit
                    claim_amount = limit
                break
        
        # Check room rent proportionate deduction
        room_rent = claim.get('room_rent_per_day', 0)
        room_limit = self.policy['room_rent_limit_per_day']
        
        if room_rent > room_limit:
            proportion = room_limit / room_rent
            breakdown['room_rent_proportion_applied'] = True
            breakdown['room_rent_proportion'] = proportion
            claim_amount = claim_amount * proportion
        
        breakdown['amount_after_limits'] = claim_amount
        
        # Apply deductible
        if claim_amount > self.policy['deductible']:
            amount_after_deductible = claim_amount - self.policy['deductible']
        else:
            amount_after_deductible = 0
        
        breakdown['amount_after_deductible'] = amount_after_deductible
        
        # Apply co-payment
        co_payment_amount = amount_after_deductible * (self.policy['co_payment_percentage'] / 100)
        payable_amount = amount_after_deductible - co_payment_amount
        
        breakdown['co_payment_amount'] = co_payment_amount
        breakdown['final_payable_amount'] = payable_amount
        
        return payable_amount, breakdown
    
    def _calculate_days_since_policy(self, policy_start_date: str, claim_date: str) -> int:
        """Calculate days between policy start and claim date"""
        try:
            if not policy_start_date or not claim_date:
                return 180
            
            start = datetime.strptime(policy_start_date, '%Y-%m-%d')
            claim = datetime.strptime(claim_date, '%Y-%m-%d')
            return (claim - start).days
        except:
            return 180
    
    def _calculate_submission_days(self, discharge_date: str, submission_date: str) -> int:
        """Calculate days between discharge and claim submission"""
        try:
            if not discharge_date or not submission_date:
                return 15
            
            discharge = datetime.strptime(discharge_date, '%Y-%m-%d')
            submission = datetime.strptime(submission_date, '%Y-%m-%d')
            return (submission - discharge).days
        except:
            return 15
    
    def _is_treatment_covered(self, treatment: str) -> bool:
        """Check if treatment is in covered list"""
        if not treatment:
            return True
        
        treatment_lower = treatment.lower() if treatment else ''
        covered_treatments = [t.lower() for t in self.policy.get('covered_treatments', [])]
        
        for covered in covered_treatments:
            if covered in treatment_lower or treatment_lower in covered:
                return True
        
        return False
    
    def _is_treatment_excluded(self, treatment: str) -> bool:
        """Check if treatment is explicitly excluded"""
        if not treatment:
            return False
        
        treatment_lower = treatment.lower() if treatment else ''
        exclusions = [e.lower() for e in self.policy.get('exclusions', [])]
        
        for exclusion in exclusions:
            if exclusion in treatment_lower or treatment_lower in exclusion:
                return True
        
        return False


if __name__ == "__main__":
    # Test coverage validation
    
    test_claim = {
        "claim_id": "CLM-001",
        "claim_amount": 85000,
        "policy_start_date": "2024-01-01",
        "claim_date": "2024-06-15",
        "discharge_date": "2024-06-10",
        "claim_submission_date": "2024-06-20",
        "hospital_name": "Apollo Hospitals",
        "room_rent_per_day": 4000,
        "treatment": "Appendectomy Surgery",
        "diagnosis": "Acute Appendicitis",
        "is_accident": False,
        "pre_existing_condition": False
    }
    
    validator = CoverageValidator('../config/policy.json')
    
    # Validate coverage
    is_covered, reasons, details = validator.validate_coverage(test_claim)
    
    print("Coverage Validation Result:")
    print("="*60)
    print(f"Is Covered: {is_covered}")
    if not is_covered:
        print("\nRejection Reasons:")
        for reason in reasons:
            print(f"  - {reason}")
    
    print("\nValidation Details:")
    for key, value in details.items():
        print(f"  {key}: {value}")
    
    # Calculate payable amount
    print("\n" + "="*60)
    print("Payable Amount Calculation:")
    print("="*60)
    
    payable, breakdown = validator.calculate_payable_amount(test_claim)
    
    for key, value in breakdown.items():
        print(f"  {key}: {value}")
    
    print(f"\n✓ Final Payable Amount: ₹{payable:,.2f}")
