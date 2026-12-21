"""KPI calculations."""
from .utils import days_between, mean, pct, money

class MetricsEngine:
    def __init__(self, repo, workflow=None):
        self.repo=repo; self.workflow=workflow
    def cycle_time_days(self, as_of=None):
        claims=self.repo.all("claims")
        if not claims: return 0.0
        values=[]
        for c in claims:
            end=as_of or c.filed_date
            values.append(max(0,days_between(c.filed_date,end)))
        return round(mean(values),2)
    def filing_lag_days(self):
        claims=self.repo.all("claims")
        if not claims: return 0.0
        return round(mean([days_between(c.incident_date,c.filed_date) for c in claims]),2)
    def settlement_rate(self):
        claims=self.repo.all("claims")
        return pct(sum(1 for c in claims if c.status in ("settled","closed")),len(claims))
    def reopen_rate(self):
        claims=self.repo.all("claims")
        return pct(sum(1 for c in claims if c.status=="reopened"),len(claims))
    def payout_ratio(self):
        claimed=sum(c.amount_claimed for c in self.repo.all("claims"))
        paid=sum(p.amount for p in self.repo.all("payments"))
        return round(paid/claimed,4) if claimed else 0.0
    def kpis(self, as_of=None):
        claims=self.repo.all("claims")
        return {"claims":len(claims),"open":sum(1 for c in claims if c.is_open),
                "settlement_rate_pct":self.settlement_rate(),"reopen_rate_pct":self.reopen_rate(),
                "avg_filing_lag_days":self.filing_lag_days(),"payout_ratio":self.payout_ratio(),
                "total_paid":money(sum(p.amount for p in self.repo.all("payments"))),
                "overdue":len(self.workflow.overdue_claims(claims,as_of)) if (self.workflow and as_of) else 0}
