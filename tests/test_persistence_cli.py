import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from insurance_claims_analytics import InsuranceClaimsAPI
from insurance_claims_analytics.errors import (ValidationError, NotFoundError,
    CoverageError, InvalidTransitionError, DuplicateError)

import io, json, tempfile
from pathlib import Path
from insurance_claims_analytics.cli import main as cli_main
class TestPersistenceCli(unittest.TestCase):
    def setUp(self): self.api=InsuranceClaimsAPI.demo()
    def test_json_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=str(Path(tmp)/"portfolio.json")
            self.api.save_json(path)
            loaded=InsuranceClaimsAPI.load_json(path)
            self.assertEqual(loaded.summary()["claims"],5)
            self.assertEqual(loaded.claims.get("claim_005").fraud_score,
                             self.api.claims.get("claim_005").fraud_score)
    def test_sqlite_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=str(Path(tmp)/"portfolio.sqlite3")
            self.api.save_sqlite(path)
            loaded=InsuranceClaimsAPI.load_sqlite(path)
            self.assertEqual(loaded.health()["counts"]["policies"],4)
    def test_export_csv(self):
        csv_text=self.api.export_claims_csv()
        self.assertIn("claim_001",csv_text); self.assertIn("amount_claimed",csv_text)
    def test_export_json(self):
        rows=json.loads(self.api.export_claims_json()); self.assertEqual(len(rows),5)
    def test_import_json(self):
        payload=json.dumps([{"policy_id":"policy_auto_ada","claim_type":"auto",
            "amount_claimed":1500,"incident_date":"2024-06-01","filed_date":"2024-06-03",
            "description":"Windshield replacement","severity":"low"}])
        created=self.api.import_claims_json(payload)
        self.assertEqual(len(created),1); self.assertEqual(self.api.summary()["claims"],6)
    def test_import_csv(self):
        text=("policy_id,claim_type,amount_claimed,incident_date,filed_date,description,severity\n"
              "policy_home_alan,home,900,2024-06-01,2024-06-02,Fence repair,low\n")
        created=self.api.import_claims_csv(text); self.assertEqual(len(created),1)
    def test_import_invalid_json(self):
        with self.assertRaises(ValidationError): self.api.import_claims_json("{nope")
    def test_cli_demo(self):
        out=io.StringIO(); self.assertEqual(cli_main(["demo"],out=out),0)
        self.assertEqual(json.loads(out.getvalue())["claims"],5)
    def test_cli_report(self):
        out=io.StringIO(); self.assertEqual(cli_main(["report"],out=out),0)
        self.assertIn("Insurance Claims Analytics Report",out.getvalue())
    def test_cli_search(self):
        out=io.StringIO(); self.assertEqual(cli_main(["search","water"],out=out),0)
        self.assertEqual(json.loads(out.getvalue())[0]["id"],"claim_002")
    def test_cli_export_csv(self):
        out=io.StringIO(); self.assertEqual(cli_main(["export","--format","csv"],out=out),0)
        self.assertIn("claim_001",out.getvalue())
    def test_cli_premium(self):
        out=io.StringIO()
        self.assertEqual(cli_main(["premium","auto","50000","--region","north"],out=out),0)
        self.assertGreater(json.loads(out.getvalue())["estimated_premium"],0)
    def test_cli_health_and_fraud(self):
        out=io.StringIO(); cli_main(["health"],out=out)
        self.assertEqual(json.loads(out.getvalue())["status"],"ok")
        out=io.StringIO(); cli_main(["fraud"],out=out)
        self.assertEqual(json.loads(out.getvalue())[0]["id"],"claim_005")
    def test_empty_portfolio(self):
        api=InsuranceClaimsAPI()
        self.assertEqual(api.summary()["claims"],0)
        self.assertEqual(api.summary()["loss_ratio"],0.0)
        self.assertIn("Claims: 0",api.report_markdown())

if __name__=="__main__": unittest.main()
