"""Runnable demo: PYTHONPATH=src python3 examples/demo.py"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from insurance_claims_analytics import InsuranceClaimsAPI

def main():
    api = InsuranceClaimsAPI.demo()
    print(json.dumps(api.summary(), indent=2, sort_keys=True))
    print()
    print(api.report_markdown())
    print("Flagged claims:")
    for claim in sorted(api.repo.all("claims"), key=lambda c: -c.fraud_score):
        print(f"  {claim.id}: score={claim.fraud_score} flags={claim.flags}")

if __name__ == "__main__":
    main()
