"""Portfolio analytics aggregations."""
from collections import Counter, defaultdict
from .utils import money, mean, median, percentile, month_key, quarter_key, pct

class AnalyticsEngine:
    def __init__(self, repo):
        self.repo=repo
    def _group(self, claims, attr):
        counts=Counter(); claimed=defaultdict(float); approved=defaultdict(float)
        for c in claims:
            key=getattr(c,attr)
            counts[key]+=1; claimed[key]+=c.amount_claimed; approved[key]+=c.amount_approved
        return {k:{"count":counts[k],"claimed":money(claimed[k]),"approved":money(approved[k]),
                   "avg_claimed":money(claimed[k]/counts[k])} for k in sorted(counts)}
    def summary(self):
        claims=self.repo.all("claims"); policies=self.repo.all("policies")
        claimed=[c.amount_claimed for c in claims]
        total_claimed=money(sum(claimed)); total_approved=money(sum(c.amount_approved for c in claims))
        total_premium=money(sum(p.premium for p in policies if p.is_active))
        return {
            "policyholders":self.repo.count("policyholders"),"policies":len(policies),
            "active_policies":sum(1 for p in policies if p.is_active),
            "claims":len(claims),"open_claims":sum(1 for c in claims if c.is_open),
            "total_claimed":total_claimed,"total_approved":total_approved,
            "total_premium":total_premium,"avg_claimed":money(mean(claimed)),
            "median_claimed":money(median(claimed)),"p90_claimed":money(percentile(claimed,90)),
            "max_claimed":money(max(claimed)) if claimed else 0.0,
            "approval_rate_pct":pct(sum(1 for c in claims if c.status in ("approved","partially_approved","settled")),len(claims)),
            "denial_rate_pct":pct(sum(1 for c in claims if c.status=="denied"),len(claims)),
            "loss_ratio":round(total_approved/total_premium,4) if total_premium else 0.0,
            "avg_fraud_score":round(mean([c.fraud_score for c in claims]),2) if claims else 0.0,
        }
    def by_status(self): return self._group(self.repo.all("claims"),"status")
    def by_type(self): return self._group(self.repo.all("claims"),"claim_type")
    def by_region(self): return self._group(self.repo.all("claims"),"region")
    def by_severity(self): return self._group(self.repo.all("claims"),"severity")
    def monthly_trend(self):
        buckets={}
        for c in self.repo.all("claims"):
            key=month_key(c.filed_date)
            row=buckets.setdefault(key,{"count":0,"claimed":0.0,"approved":0.0})
            row["count"]+=1; row["claimed"]+=c.amount_claimed; row["approved"]+=c.amount_approved
        return {k:{"count":v["count"],"claimed":money(v["claimed"]),"approved":money(v["approved"])}
                for k,v in sorted(buckets.items())}
    def quarterly_trend(self):
        buckets=Counter()
        for c in self.repo.all("claims"):
            buckets[quarter_key(c.filed_date)]+=1
        return dict(sorted(buckets.items()))
    def top_policyholders(self, limit=5):
        totals=defaultdict(lambda:{"claims":0,"claimed":0.0,"approved":0.0})
        for c in self.repo.all("claims"):
            row=totals[c.policyholder_id]; row["claims"]+=1
            row["claimed"]+=c.amount_claimed; row["approved"]+=c.amount_approved
        ranked=sorted(totals.items(),key=lambda kv:kv[1]["claimed"],reverse=True)[:int(limit)]
        return [{"policyholder_id":k,"claims":v["claims"],"claimed":money(v["claimed"]),
                 "approved":money(v["approved"])} for k,v in ranked]
    def largest_claims(self, limit=5):
        rows=sorted(self.repo.all("claims"),key=lambda c:c.amount_claimed,reverse=True)[:int(limit)]
        return [c.to_dict() for c in rows]
    def adjuster_workload(self):
        return [{"adjuster_id":a.id,"full_name":a.full_name,"active_cases":a.active_cases,
                 "capacity":a.capacity,"load_ratio":a.load_ratio}
                for a in sorted(self.repo.all("adjusters"),key=lambda x:-x.load_ratio)]
    def fraud_distribution(self):
        bands={"clear":0,"monitor":0,"review":0,"investigate":0}
        for c in self.repo.all("claims"):
            if c.fraud_score>=80: bands["investigate"]+=1
            elif c.fraud_score>=60: bands["review"]+=1
            elif c.fraud_score>=30: bands["monitor"]+=1
            else: bands["clear"]+=1
        return bands
    def flag_frequency(self):
        counts=Counter()
        for c in self.repo.all("claims"):
            counts.update(c.flags)
        return dict(counts.most_common())
