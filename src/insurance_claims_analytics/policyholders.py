"""Policyholder service."""
from .models import Policyholder
from .utils import new_id
from .validation import validate_policyholder

class PolicyholderService:
    def __init__(self, repo, audit=None):
        self.repo=repo; self.audit=audit
    def create(self, full_name, email, region="unknown", joined_on="2024-01-01", risk_tier="standard", holder_id=None):
        data=validate_policyholder({"full_name":full_name,"email":email,"joined_on":joined_on})
        holder=Policyholder(id=holder_id or new_id("holder"),full_name=data["full_name"],email=data["email"],
                            region=str(region).lower(),joined_on=joined_on,risk_tier=risk_tier)
        self.repo.add("policyholders",holder)
        if self.audit: self.audit.record("policyholder",holder.id,"created")
        return holder
    def get(self, holder_id): return self.repo.get("policyholders",holder_id)
    def list(self, region=None, active_only=False):
        rows=self.repo.all("policyholders")
        if region: rows=[r for r in rows if r.region==str(region).lower()]
        if active_only: rows=[r for r in rows if r.is_active]
        return sorted(rows,key=lambda r:r.full_name)
    def deactivate(self, holder_id):
        holder=self.get(holder_id); holder.is_active=False; return holder
    def set_risk_tier(self, holder_id, tier):
        holder=self.get(holder_id); holder.risk_tier=tier; return holder
    def find_by_email(self, email):
        email=str(email).lower()
        for holder in self.repo.all("policyholders"):
            if holder.email==email: return holder
        return None
