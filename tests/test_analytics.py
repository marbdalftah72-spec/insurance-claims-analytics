import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from insurance_claims_analytics import InsuranceClaimsAPI
from insurance_claims_analytics.errors import (ValidationError, NotFoundError,
    CoverageError, InvalidTransitionError, DuplicateError)

import json
class TestAnalytics(unittest.TestCase):
    def setUp(self): self.api=InsuranceClaimsAPI.demo()
    def test_by_status(self):
        grouped=self.api.analytics.by_status()
        self.assertEqual(grouped["settled"]["count"],1)
    def test_by_type(self):
        grouped=self.api.analytics.by_type()
        self.assertEqual(grouped["auto"]["count"],2)
        self.assertEqual(grouped["home"]["claimed"],26100.0)
    def test_by_region(self):
        self.assertEqual(self.api.analytics.by_region()["north"]["count"],3)
    def test_by_severity(self):
        self.assertEqual(self.api.analytics.by_severity()["critical"]["count"],1)
    def test_monthly_trend(self):
        trend=self.api.analytics.monthly_trend()
        self.assertIn("2024-02",trend); self.assertEqual(trend["2024-02"]["count"],1)
    def test_quarterly_trend(self):
        self.assertEqual(sum(self.api.analytics.quarterly_trend().values()),5)
    def test_top_policyholders(self):
        top=self.api.analytics.top_policyholders(2)
        self.assertEqual(top[0]["policyholder_id"],"holder_ada")
    def test_largest_claims(self):
        self.assertEqual(self.api.analytics.largest_claims(1)[0]["id"],"claim_005")
    def test_adjuster_workload(self):
        rows=self.api.analytics.adjuster_workload(); self.assertEqual(len(rows),2)
    def test_fraud_distribution_sums(self):
        self.assertEqual(sum(self.api.analytics.fraud_distribution().values()),5)
    def test_flag_frequency(self):
        self.assertIn("near_coverage_limit",self.api.analytics.flag_frequency())
    def test_kpis(self):
        k=self.api.kpis("2024-06-01")
        self.assertEqual(k["claims"],5); self.assertGreater(k["overdue"],0)
        self.assertEqual(k["total_paid"],4750.0)
    def test_filing_lag(self): self.assertGreater(self.api.metrics.filing_lag_days(),0)
    def test_payout_ratio(self): self.assertTrue(0<self.api.metrics.payout_ratio()<1)
    def test_search_text(self):
        rows=self.api.search.claims("water")
        self.assertEqual([r.id for r in rows],["claim_002"])
    def test_search_filters(self):
        rows=self.api.search.claims("",claim_type="auto",min_amount=10000)
        self.assertEqual([r.id for r in rows],["claim_005"])
    def test_search_policyholders(self):
        self.assertEqual(len(self.api.search.policyholders("ada")),1)
    def test_report_markdown(self):
        md=self.api.report_markdown()
        self.assertIn("# Insurance Claims Analytics Report",md)
        self.assertIn("Loss ratio",md)
    def test_report_json_parses(self):
        payload=json.loads(self.api.report_json())
        self.assertEqual(payload["summary"]["claims"],5)
    def test_report_html(self):
        self.assertIn("<table>",self.api.report_html())

if __name__=="__main__": unittest.main()
