# Insurance Claims Analytics

A runnable, **Python standard-library-only** platform for insurance
claims operations and analytics. It models policyholders, policies, claims,
adjusters, payments, notes, notifications, and an audit trail, and layers
fraud scoring, risk scoring, workflow/SLA tracking, search, reporting,
import/export, and JSON + SQLite persistence on top.

No third-party packages are required. Python 3.10+ is enough.

## Quick start

```bash
cd project37-insurance-claims-analytics
PYTHONPATH=src python3 -m insurance_claims_analytics demo
PYTHONPATH=src python3 -m insurance_claims_analytics report
PYTHONPATH=src python3 -m insurance_claims_analytics stats
PYTHONPATH=src python3 -m insurance_claims_analytics search water
PYTHONPATH=src python3 -m insurance_claims_analytics export --format csv
PYTHONPATH=src python3 -m insurance_claims_analytics premium auto 50000 --region north
PYTHONPATH=src python3 -m insurance_claims_analytics fraud
PYTHONPATH=src python3 examples/demo.py
```

## Run the tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Use it as a library (API-like interface)

```python
from insurance_claims_analytics import InsuranceClaimsAPI

api = InsuranceClaimsAPI.demo()          # deterministic demo portfolio
print(api.summary())                     # totals, loss ratio, rates
print(api.kpis("2024-06-01"))            # settlement rate, payout ratio, overdue
print(api.report_markdown())             # full Markdown report
print(api.search.claims("water"))        # filtered search
api.save_json("portfolio.json")          # persistence
api2 = InsuranceClaimsAPI.load_json("portfolio.json")
```

Building your own portfolio:

```python
api = InsuranceClaimsAPI()
holder = api.add_policyholder("Ada Lovelace", "ada@example.com", region="north")
policy = api.add_policy(holder.id, "auto", premium=1200, deductible=500,
                        coverage_limit=50000, start_date="2024-01-01",
                        end_date="2024-12-31", region="north")
claim = api.file_claim(policy.id, "auto", 4200, "2024-02-10", "2024-02-12",
                       "Rear collision repair estimate")
api.claims.approve(claim.id, 3800)
api.payments.record(claim.id, 3800, "2024-02-20")
api.claims.settle(claim.id)
```

## Subsystems

| Module | Responsibility |
|---|---|
| `models` | Dataclasses + enums for every entity |
| `validation` | Email, amount, date, and entity validation |
| `storage` | In-memory repository, JSON + SQLite snapshots |
| `policyholders` / `policies` | Holder and policy services, premium estimation |
| `claims` | Claim lifecycle, adjuster assignment, notes |
| `payments` | Payouts, reserves, payment breakdowns |
| `workflow` | Status state machine, SLA deadlines, escalation |
| `fraud` | Rule-based fraud scoring with explainable flags |
| `risk` | Policyholder risk scores, tiers, premium adjustment |
| `analytics` | Totals, groupings, trends, loss ratio, workload |
| `metrics` | KPIs: cycle time, filing lag, settlement/payout rates |
| `search` | Text + filter search over claims/holders/policies |
| `forecasting` | Moving averages, linear trend, next-month forecasts |
| `segmentation` | Region/type segments, amount bands, cohorts, concentration |
| `compliance` | Data-quality, SLA, assignment, and fraud-handling checks |
| `reporting` | Markdown / text / HTML / JSON reports |
| `exporters` / `importers` | CSV and JSON round-trips |
| `audit` / `notifications` | Audit trail and in-app notification queue |
| `api` | One facade object exposing every subsystem |
| `cli` | Argparse command line (`demo`, `report`, `search`, ...) |
| `config` / `errors` / `utils` | Settings, exceptions, shared helpers |

## Project layout

```text
src/insurance_claims_analytics/   source package (20+ modules)
tests/                            unittest suite (50+ tests)
docs/                             architecture, API, CLI, data model, fraud rules
examples/                         runnable demo + sample data
```

## Documentation

- [Architecture](docs/architecture.md)
- [API reference](docs/api.md)
- [CLI reference](docs/cli.md)
- [Data model](docs/data-model.md)
- [Fraud and risk rules](docs/fraud-rules.md)

## Author

Ammar, AI Engineer.

## License

MIT - see [LICENSE](LICENSE).


---

## 🖼️ Project Snapshot

![Insurance Claims Analytics cover](https://capsule-render.vercel.app/api?type=waving&color=0:1e3c72,100:2a5298&height=160&section=header&text=Insurance%20Claims%20Analytics&fontSize=38&fontColor=ffffff&animation=fadeIn)

![Insurance Claims Analytics repository card](https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=insurance-claims-analytics&theme=tokyonight&hide_border=true)

[🌐 Portfolio](https://marbdalftah72-spec.github.io/portfolio/) · [🐙 GitHub Profile](https://github.com/marbdalftah72-spec)
