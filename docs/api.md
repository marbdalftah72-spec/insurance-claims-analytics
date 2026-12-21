# API reference

Everything is reached through one facade:

```python
from insurance_claims_analytics import InsuranceClaimsAPI
api = InsuranceClaimsAPI()          # empty portfolio
api = InsuranceClaimsAPI.demo()     # deterministic demo portfolio
```

## Facade attributes

`repo`, `settings`, `audit`, `notifications`, `workflow`, `fraud`, `risk`,
`policyholders`, `policies`, `claims`, `payments`, `analytics`, `metrics`,
`search`, `reports`.

## Common calls

- `api.add_policyholder(name, email, region=..., joined_on=...)`
- `api.add_policy(holder_id, policy_type, premium, deductible, coverage_limit, start_date, end_date)`
- `api.file_claim(policy_id, claim_type, amount, incident_date, filed_date, description)`
- `api.claims.approve(claim_id, amount)`, `deny`, `settle`, `reopen`, `transition`
- `api.claims.assign_adjuster(claim_id)` - best available adjuster by
  specialization, region, then load
- `api.payments.record(claim_id, amount, date)`, `total_paid()`, `total_reserve()`
- `api.summary()`, `api.kpis(as_of)`, `api.analytics.by_type()` etc.
- `api.report_markdown()`, `api.report_json()`, `api.report_html()`
- `api.export_claims_csv()`, `api.import_claims_json(text)`
- `api.save_json(path)` / `InsuranceClaimsAPI.load_json(path)`
- `api.save_sqlite(path)` / `InsuranceClaimsAPI.load_sqlite(path)`
- `api.health()` - status plus entity counts

Errors raise subclasses of `ClaimsError`: `ValidationError`,
`NotFoundError`, `DuplicateError`, `CoverageError`, `InvalidTransitionError`,
`PersistenceError`.
