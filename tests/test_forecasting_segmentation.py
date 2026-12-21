import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from insurance_claims_analytics import InsuranceClaimsAPI

class TestForecastingSegmentationCompliance(unittest.TestCase):
    def setUp(self): self.api=InsuranceClaimsAPI.demo()
    def test_monthly_series(self):
        self.assertEqual(len(self.api.forecasting.monthly_series()),5)
    def test_moving_average(self):
        self.assertEqual(self.api.forecasting.moving_average([1,2,3],window=2),[1.0,1.5,2.5])
    def test_linear_trend(self):
        trend=self.api.forecasting.linear_trend([1,2,3,4])
        self.assertAlmostEqual(trend["slope"],1.0)
    def test_forecast_next_months(self):
        rows=self.api.forecasting.forecast_next_months(3)
        self.assertEqual(len(rows),3)
        self.assertTrue(all(r["forecast_claimed"]>=0 for r in rows))
    def test_segmentation_region_type(self):
        seg=self.api.segmentation.by_region_and_type()
        self.assertEqual(seg["north:auto"]["count"],2)
    def test_amount_bands_sum(self):
        self.assertEqual(sum(self.api.segmentation.amount_bands().values()),5)
    def test_holder_cohorts(self):
        cohorts=self.api.segmentation.holder_cohorts()
        self.assertEqual(sum(v["holders"] for v in cohorts.values()),3)
    def test_concentration(self):
        result=self.api.segmentation.concentration(1)
        self.assertGreater(result["share_pct"],50)
    def test_repeat_claimants(self):
        self.assertEqual(self.api.segmentation.repeat_claimants(2),{"holder_ada":3})
    def test_compliance_summary(self):
        summary=self.api.compliance.summary("2024-06-01")
        self.assertIn("sla_overdue",summary["by_issue"])
        self.assertGreater(summary["total_issues"],0)

if __name__=="__main__": unittest.main()
