import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from insurance_claims_analytics import InsuranceClaimsAPI
from insurance_claims_analytics.errors import (ValidationError, NotFoundError,
    CoverageError, InvalidTransitionError, DuplicateError)

from insurance_claims_analytics.utils import (money, pct, median, percentile,
    month_key, quarter_key, slugify, days_between, clamp)
from insurance_claims_analytics.config import Settings
from insurance_claims_analytics.validation import validate_email
class TestUtils(unittest.TestCase):
    def test_money_rounding(self): self.assertEqual(money("1.005"),1.01)
    def test_pct(self): self.assertEqual(pct(1,4),25.0); self.assertEqual(pct(1,0),0.0)
    def test_median(self): self.assertEqual(median([1,3,2]),2.0); self.assertEqual(median([1,2]),1.5)
    def test_percentile(self): self.assertEqual(percentile([1,2,3,4,5],100),5.0)
    def test_month_and_quarter_keys(self):
        self.assertEqual(month_key("2024-02-10"),"2024-02")
        self.assertEqual(quarter_key("2024-05-10"),"2024-Q2")
    def test_slugify_and_clamp(self):
        self.assertEqual(slugify("Hello World!"),"hello-world")
        self.assertEqual(clamp(150,0,100),100)
    def test_days_between(self): self.assertEqual(days_between("2024-01-01","2024-01-11"),10)
    def test_settings_region_factor(self):
        s=Settings(); self.assertEqual(s.region_factor("north"),1.05)
        self.assertEqual(s.region_factor("nowhere"),1.0)
    def test_validate_email_normalizes(self):
        self.assertEqual(validate_email("  ADA@Example.COM "),"ada@example.com")

if __name__=="__main__": unittest.main()
