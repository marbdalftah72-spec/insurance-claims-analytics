import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from insurance_claims_analytics import InsuranceClaimsAPI
from insurance_claims_analytics.errors import (ValidationError, NotFoundError,
    CoverageError, InvalidTransitionError, DuplicateError)

class TestClaims(unittest.TestCase):
    def setUp(self): self.api=InsuranceClaimsAPI.demo()
    def test_file_claim(self):
        c=self.api.file_claim("policy_home_alan","home",2000,"2024-06-01","2024-06-02","Leak repair")
        self.assertEqual(c.status,"filed"); self.assertEqual(c.policyholder_id,"holder_alan")
    def test_claim_over_coverage_rejected(self):
        with self.assertRaises(CoverageError):
            self.api.file_claim("policy_travel_grace","travel",99999,"2024-06-01","2024-06-02","Big trip loss")
    def test_claim_negative_amount_rejected(self):
        with self.assertRaises(ValidationError):
            self.api.file_claim("policy_home_alan","home",-5,"2024-06-01","2024-06-02","Leak repair")
    def test_claim_filed_before_incident_rejected(self):
        with self.assertRaises(ValidationError):
            self.api.file_claim("policy_home_alan","home",500,"2024-06-05","2024-06-02","Leak repair")
    def test_claim_unknown_type_rejected(self):
        with self.assertRaises(ValidationError):
            self.api.file_claim("policy_home_alan","spaceship",500,"2024-06-01","2024-06-02","Leak repair")
    def test_approve_full_and_partial(self):
        c=self.api.file_claim("policy_home_alan","home",2000,"2024-06-01","2024-06-02","Leak repair")
        self.api.claims.approve(c.id,1500)
        self.assertEqual(c.status,"partially_approved"); self.assertEqual(c.amount_approved,1500)
    def test_approve_over_claimed_rejected(self):
        with self.assertRaises(ValidationError): self.api.claims.approve("claim_002",999999)
    def test_deny_claim(self):
        c=self.api.file_claim("policy_home_alan","home",2000,"2024-06-01","2024-06-02","Leak repair")
        self.api.claims.deny(c.id); self.assertEqual(c.status,"denied")
    def test_invalid_transition_rejected(self):
        with self.assertRaises(InvalidTransitionError):
            self.api.claims.transition("claim_001","filed")
    def test_workflow_allowed(self):
        self.assertIn("under_review",self.api.workflow.allowed("filed"))
        self.assertTrue(self.api.workflow.can_transition("approved","settled"))
        self.assertFalse(self.api.workflow.can_transition("approved","filed"))
    def test_assign_adjuster_auto(self):
        c=self.api.file_claim("policy_auto_ada","auto",1000,"2024-06-01","2024-06-02","Mirror damage")
        self.api.claims.assign_adjuster(c.id)
        self.assertEqual(c.adjuster_id,"adjuster_maya")
    def test_assign_adjuster_explicit(self):
        self.api.claims.assign_adjuster("claim_004","adjuster_omar")
        self.assertEqual(self.api.claims.get("claim_004").adjuster_id,"adjuster_omar")
    def test_notes(self):
        self.api.claims.add_note("claim_002","omar","Second note body")
        self.assertEqual(len(self.api.claims.notes_for("claim_002")),2)
    def test_open_claims(self):
        ids={c.id for c in self.api.claims.open_claims()}
        self.assertIn("claim_002",ids); self.assertNotIn("claim_001",ids)
    def test_list_filters(self):
        self.assertEqual(len(self.api.claims.list(claim_type="home")),2)
        self.assertEqual(len(self.api.claims.list(region="north")),3)
    def test_reopen_settled(self):
        self.api.claims.reopen("claim_001")
        self.assertEqual(self.api.claims.get("claim_001").status,"reopened")
    def test_sla_overdue(self):
        claim=self.api.claims.get("claim_002")
        self.assertTrue(self.api.workflow.is_overdue(claim,"2024-06-01"))
        self.assertEqual(self.api.workflow.escalation_level(claim,"2024-09-01"),"critical")
    def test_notification_sent_on_filing(self):
        before=self.api.notifications.unread_count("ada@example.com")
        self.api.file_claim("policy_auto_ada","auto",700,"2024-06-01","2024-06-02","Scratch repair")
        self.assertEqual(self.api.notifications.unread_count("ada@example.com"),before+1)
    def test_audit_trail_recorded(self):
        events=self.api.audit.for_entity("claim_001")
        self.assertTrue(any(e.action=="filed" for e in events))

if __name__=="__main__": unittest.main()
