import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from insurance_claims_analytics import InsuranceClaimsAPI
from insurance_claims_analytics.errors import (ValidationError, NotFoundError,
    CoverageError, InvalidTransitionError, DuplicateError)

class TestCore(unittest.TestCase):
    def setUp(self): self.api=InsuranceClaimsAPI.demo()
    def test_demo_counts(self):
        h=self.api.health(); self.assertEqual(h["status"],"ok")
        self.assertEqual(h["counts"]["policyholders"],3)
        self.assertEqual(h["counts"]["claims"],5)
    def test_summary_totals(self):
        s=self.api.summary(); self.assertEqual(s["claims"],5)
        self.assertEqual(s["total_claimed"],80250.0)
        self.assertGreater(s["loss_ratio"],0)
    def test_add_policyholder(self):
        h=self.api.add_policyholder("New Person","new@example.com",region="west")
        self.assertEqual(self.api.policyholders.get(h.id).email,"new@example.com")
    def test_invalid_email_rejected(self):
        with self.assertRaises(ValidationError):
            self.api.add_policyholder("Bad Email","not-an-email")
    def test_short_name_rejected(self):
        with self.assertRaises(ValidationError):
            self.api.add_policyholder("X","x@example.com")
    def test_duplicate_id_rejected(self):
        with self.assertRaises(DuplicateError):
            self.api.add_policyholder("Ada Clone","clone@example.com",holder_id="holder_ada")
    def test_find_by_email(self):
        self.assertEqual(self.api.policyholders.find_by_email("ADA@example.com").id,"holder_ada")
        self.assertIsNone(self.api.policyholders.find_by_email("none@example.com"))
    def test_deactivate_holder(self):
        self.api.policyholders.deactivate("holder_ada")
        self.assertFalse(self.api.policyholders.get("holder_ada").is_active)
    def test_missing_holder_raises(self):
        with self.assertRaises(NotFoundError): self.api.policyholders.get("nope")
    def test_policy_creation_and_coverage_date(self):
        self.assertTrue(self.api.policies.covers_date("policy_auto_ada","2024-06-01"))
        self.assertFalse(self.api.policies.covers_date("policy_auto_ada","2025-06-01"))
    def test_policy_validation_deductible(self):
        with self.assertRaises(ValidationError):
            self.api.add_policy("holder_ada","auto",100,60000,50000,"2024-01-01","2024-12-31")
    def test_policy_date_order(self):
        with self.assertRaises(ValidationError):
            self.api.add_policy("holder_ada","auto",100,100,5000,"2024-12-31","2024-01-01")
    def test_estimate_premium_positive(self):
        v=self.api.policies.estimate_premium("auto",50000,region="north")
        self.assertGreater(v,0)
    def test_estimate_premium_risk_ordering(self):
        low=self.api.policies.estimate_premium("auto",50000,risk_tier="preferred")
        high=self.api.policies.estimate_premium("auto",50000,risk_tier="high")
        self.assertLess(low,high)
    def test_remaining_coverage(self):
        self.assertEqual(self.api.policies.remaining_coverage("policy_auto_ada"),50000-3800)
    def test_total_premium(self):
        self.assertEqual(self.api.policies.total_premium(),3500.0)
    def test_cancel_policy(self):
        self.api.policies.cancel("policy_travel_grace")
        self.assertEqual(self.api.policies.get("policy_travel_grace").status,"cancelled")

if __name__=="__main__": unittest.main()
