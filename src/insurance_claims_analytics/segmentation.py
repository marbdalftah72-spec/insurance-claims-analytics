"""Portfolio segmentation and cohort analysis."""
from collections import defaultdict
from .utils import money, pct

class SegmentationEngine:
    def __init__(self, repo):
        self.repo=repo
    def by_region_and_type(self):
        buckets=defaultdict(lambda:{"count":0,"claimed":0.0,"approved":0.0})
        for c in self.repo.all("claims"):
            row=buckets[(c.region,c.claim_type)]
            row["count"]+=1; row["claimed"]+=c.amount_claimed; row["approved"]+=c.amount_approved
        return {f"{region}:{ctype}":{"count":v["count"],"claimed":money(v["claimed"]),
                "approved":money(v["approved"])} for (region,ctype),v in sorted(buckets.items())}
    def amount_bands(self):
        bands={"under_1k":0,"1k_to_10k":0,"10k_to_50k":0,"over_50k":0}
        for c in self.repo.all("claims"):
            if c.amount_claimed<1000: bands["under_1k"]+=1
            elif c.amount_claimed<10000: bands["1k_to_10k"]+=1
            elif c.amount_claimed<50000: bands["10k_to_50k"]+=1
            else: bands["over_50k"]+=1
        return bands
    def holder_cohorts(self):
        """Group holders by join year with their claim totals."""
        cohorts=defaultdict(lambda:{"holders":0,"claims":0,"claimed":0.0})
        for holder in self.repo.all("policyholders"):
            year=str(holder.joined_on)[:4]
            cohorts[year]["holders"]+=1
        holder_year={h.id:str(h.joined_on)[:4] for h in self.repo.all("policyholders")}
        for c in self.repo.all("claims"):
            year=holder_year.get(c.policyholder_id,"unknown")
            cohorts[year]["claims"]+=1; cohorts[year]["claimed"]+=c.amount_claimed
        return {year:{"holders":v["holders"],"claims":v["claims"],"claimed":money(v["claimed"])}
                for year,v in sorted(cohorts.items())}
    def concentration(self, top_n=3):
        totals=defaultdict(float)
        for c in self.repo.all("claims"):
            totals[c.policyholder_id]+=c.amount_claimed
        grand=sum(totals.values())
        top=sum(sorted(totals.values(),reverse=True)[:int(top_n)])
        return {"top_n":int(top_n),"share_pct":pct(top,grand),"holders_with_claims":len(totals)}
    def repeat_claimants(self, minimum=2):
        counts=defaultdict(int)
        for c in self.repo.all("claims"):
            counts[c.policyholder_id]+=1
        return {holder:count for holder,count in sorted(counts.items()) if count>=int(minimum)}
