import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from insurance_claims_analytics import InsuranceClaimsAPI
from insurance_claims_analytics.errors import (ValidationError, NotFoundError,
    CoverageError, InvalidTransitionError, DuplicateError)

class TestPaymentsFraudRisk(unittest.TestCase):
    def setUp(self): self.api=InsuranceClaimsAPI.demo()
    def test_total_paid(self): self.assertEqual(self.api.payments.total_paid(),4750.0)
    def test_paid_for_claim(self): self.assertEqual(self.api.payments.paid_for_claim("claim_001"),3800.0)
    def test_record_payment(self):
        self.api.claims.approve("claim_002",10000)
        self.api.payments.record("claim_002",4000,"2024-03-20")
        self.assertEqual(self.api.payments.paid_for_claim("claim_002"),4000.0)
    def test_overpayment_rejected(self):
        with self.assertRaises(ValidationError):
            self.api.payments.record("claim_003",5000,"2024-04-15")
    def test_reserve(self):
        self.api.claims.approve("claim_002",10000)
        self.api.payments.record("claim_002",4000,"2024-03-20")
        self.assertEqual(self.api.payments.reserve_for_claim("claim_002"),6000.0)
    def test_payments_by_method(self):
        self.assertEqual(self.api.payments.by_method()["bank_transfer"],4750.0)
    def test_fraud_flags_suspicious_claim(self):
        c=self.api.claims.get("claim_005")
        self.assertGreaterEqual(c.fraud_score,50)
        self.assertIn("near_coverage_limit",c.flags)
        self.assertIn("suspicious_keyword",c.flags)
    def test_fraud_band(self):
        self.assertEqual(self.api.fraud.band(90),"investigate")
        self.assertEqual(self.api.fraud.band(65),"review")
        self.assertEqual(self.api.fraud.band(10),"clear")
    def test_fraud_score_all(self):
        scores=self.api.fraud.score_all(); self.assertEqual(len(scores),5)
    def test_fraud_flagged_threshold(self):
        flagged=self.api.fraud.flagged(50)
        self.assertTrue(any(c.id=="claim_005" for c in flagged))
    def test_clean_claim_low_fraud(self):
        self.assertLess(self.api.claims.get("claim_003").fraud_score,30)
    def test_risk_score_range(self):
        score=self.api.risk.policyholder_score("holder_ada")
        self.assertTrue(0<=score<=100)
    def test_risk_tier_mapping(self):
        self.assertEqual(self.api.risk.tier_for_score(90),"high")
        self.assertEqual(self.api.risk.tier_for_score(10),"preferred")
    def test_premium_adjustment(self):
        adjusted=self.api.risk.premium_adjustment(1000,"holder_ada")
        self.assertGreater(adjusted,0)
    def test_portfolio_risk(self):
        r=self.api.risk.portfolio_risk(); self.assertEqual(r["holders"],3)

if __name__=="__main__": unittest.main()
