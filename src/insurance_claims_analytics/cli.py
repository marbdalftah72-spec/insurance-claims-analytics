"""Command line interface.

Run with:  PYTHONPATH=src python3 -m insurance_claims_analytics.cli demo
"""
from __future__ import annotations
import argparse, json, sys
from .api import InsuranceClaimsAPI
from .errors import ClaimsError

def build_parser():
    parser=argparse.ArgumentParser(prog="insurance-claims",description="Insurance Claims Analytics")
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("demo",help="Print demo portfolio summary as JSON")
    sub.add_parser("stats",help="Print demo summary and KPIs")
    report=sub.add_parser("report",help="Print a report")
    report.add_argument("--format",choices=["markdown","json","html","text"],default="markdown")
    search=sub.add_parser("search",help="Search demo claims")
    search.add_argument("query")
    search.add_argument("--min-amount",type=float,default=None)
    export=sub.add_parser("export",help="Export demo claims")
    export.add_argument("--format",choices=["csv","json"],default="csv")
    premium=sub.add_parser("premium",help="Estimate a premium")
    premium.add_argument("policy_type")
    premium.add_argument("coverage_limit",type=float)
    premium.add_argument("--region",default="unknown")
    premium.add_argument("--risk-tier",default="standard")
    premium.add_argument("--deductible",type=float,default=0)
    sub.add_parser("health",help="Print health/counts for the demo portfolio")
    sub.add_parser("fraud",help="List flagged demo claims")
    return parser

def main(argv=None, out=None):
    out=out or sys.stdout
    args=build_parser().parse_args(argv)
    api=InsuranceClaimsAPI.demo()
    try:
        if args.command=="demo":
            print(json.dumps(api.summary(),indent=2,sort_keys=True),file=out)
        elif args.command=="stats":
            print(json.dumps({"summary":api.summary(),"kpis":api.kpis("2024-06-01")},indent=2,sort_keys=True),file=out)
        elif args.command=="report":
            text={"markdown":api.report_markdown,"json":api.report_json,
                  "html":api.report_html,"text":api.reports.text}[args.format]()
            print(text,file=out)
        elif args.command=="search":
            rows=api.search.claims(args.query,min_amount=args.min_amount)
            print(json.dumps([r.to_dict() for r in rows],indent=2,sort_keys=True),file=out)
        elif args.command=="export":
            print(api.export_claims_csv() if args.format=="csv" else api.export_claims_json(),file=out)
        elif args.command=="premium":
            value=api.policies.estimate_premium(args.policy_type,args.coverage_limit,
                                                region=args.region,risk_tier=args.risk_tier,deductible=args.deductible)
            print(json.dumps({"policy_type":args.policy_type,"coverage_limit":args.coverage_limit,
                              "estimated_premium":value},indent=2),file=out)
        elif args.command=="health":
            print(json.dumps(api.health(),indent=2,sort_keys=True),file=out)
        elif args.command=="fraud":
            rows=[{"id":c.id,"fraud_score":c.fraud_score,"flags":c.flags,"band":api.fraud.band(c.fraud_score)}
                  for c in sorted(api.repo.all("claims"),key=lambda c:-c.fraud_score)]
            print(json.dumps(rows,indent=2),file=out)
    except ClaimsError as exc:
        print(f"error: {exc}",file=sys.stderr)
        return 2
    return 0

if __name__=="__main__":
    raise SystemExit(main())
