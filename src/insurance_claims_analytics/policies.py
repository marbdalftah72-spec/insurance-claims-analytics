"""Policy service and premium calculation."""
from .errors import ValidationError
from .models import Policy
from .utils import new_id, parse_date, money
from .validation import validate_policy

BASE_RATES={"auto":0.045,"home":0.012,"health":0.08,"life":0.02,"travel":0.03,"commercial":0.035,"liability":0.025,"other":0.03}

class PolicyService:
    def __init__(self, repo, settings=None, audit=None):
        self.repo=repo; self.settings=settings; self.audit=audit
    def create(self, policyholder_id, policy_type, premium, deductible, coverage_limit,
               start_date, end_date, status="active", region="unknown", policy_id=None):
        self.repo.get("policyholders",policyholder_id)
        data=validate_policy({"policyholder_id":policyholder_id,"policy_type":policy_type,"premium":premium,
            "deductible":deductible,"coverage_limit":coverage_limit,"start_date":start_date,
            "end_date":end_date,"status":status})
        policy=Policy(id=policy_id or new_id("policy"),region=str(region).lower(),**data)
        self.repo.add("policies",policy)
        if self.audit: self.audit.record("policy",policy.id,"created")
        return policy
    def get(self, policy_id): return self.repo.get("policies",policy_id)
    def list(self, policyholder_id=None, status=None, policy_type=None):
        rows=self.repo.all("policies")
        if policyholder_id: rows=[r for r in rows if r.policyholder_id==policyholder_id]
        if status: rows=[r for r in rows if r.status==str(status).lower()]
        if policy_type: rows=[r for r in rows if r.policy_type==str(policy_type).lower()]
        return rows
    def covers_date(self, policy_id, on_date):
        policy=self.get(policy_id)
        return parse_date(policy.start_date) <= parse_date(on_date) <= parse_date(policy.end_date)
    def remaining_coverage(self, policy_id):
        policy=self.get(policy_id)
        used=sum(c.amount_approved for c in self.repo.all("claims") if c.policy_id==policy_id)
        return money(max(0.0,policy.coverage_limit-used))
    def estimate_premium(self, policy_type, coverage_limit, region="unknown", risk_tier="standard", deductible=0):
        rate=BASE_RATES.get(str(policy_type).lower())
        if rate is None: raise ValidationError("unknown policy_type")
        tier_factor={"preferred":0.85,"standard":1.0,"elevated":1.35,"high":1.8}.get(str(risk_tier).lower(),1.0)
        region_factor=self.settings.region_factor(region) if self.settings else 1.0
        deductible_discount=max(0.7,1.0-(float(deductible)/max(1.0,float(coverage_limit)))*2)
        return money(float(coverage_limit)*rate*tier_factor*region_factor*deductible_discount)
    def cancel(self, policy_id):
        policy=self.get(policy_id); policy.status="cancelled"; return policy
    def total_premium(self, status="active"):
        rows=self.list(status=status) if status else self.repo.all("policies")
        return money(sum(p.premium for p in rows))
