"""Risk scoring for policyholders and policies."""
from .utils import clamp, money

class RiskEngine:
    def __init__(self, repo, settings=None):
        self.repo=repo; self.settings=settings
    def policyholder_score(self, holder_id):
        claims=[c for c in self.repo.all("claims") if c.policyholder_id==holder_id]
        score=20.0+min(40,len(claims)*8)
        score+=sum(10 for c in claims if c.fraud_score>=60)
        score+=sum(5 for c in claims if c.severity in ("high","critical"))
        total=sum(c.amount_claimed for c in claims)
        if total>100000: score+=15
        elif total>50000: score+=8
        return round(clamp(score,0,100),2)
    def tier_for_score(self, score):
        if score>=75: return "high"
        if score>=55: return "elevated"
        if score<=25: return "preferred"
        return "standard"
    def refresh_tier(self, holder_id):
        holder=self.repo.get("policyholders",holder_id)
        holder.risk_tier=self.tier_for_score(self.policyholder_score(holder_id))
        return holder
    def premium_adjustment(self, base_premium, holder_id):
        score=self.policyholder_score(holder_id)
        factor=0.9 if score<=25 else 1.0 if score<55 else 1.25 if score<75 else 1.6
        return money(float(base_premium)*factor)
    def portfolio_risk(self):
        holders=self.repo.all("policyholders")
        if not holders: return {"average_score":0.0,"high_risk":0,"holders":0}
        scores=[self.policyholder_score(h.id) for h in holders]
        return {"average_score":round(sum(scores)/len(scores),2),
                "high_risk":sum(1 for s in scores if s>=75),"holders":len(holders)}
