"""Search and filtering over claims and policyholders."""

class SearchEngine:
    def __init__(self, repo):
        self.repo=repo
    def claims(self, query="", status=None, claim_type=None, region=None,
               min_amount=None, max_amount=None, min_fraud=None):
        q=str(query).lower().strip()
        rows=[]
        for c in self.repo.all("claims"):
            haystack=" ".join([c.id,c.description,c.claim_type,c.status,c.region]).lower()
            if q and q not in haystack: continue
            if status and c.status!=str(status).lower(): continue
            if claim_type and c.claim_type!=str(claim_type).lower(): continue
            if region and c.region!=str(region).lower(): continue
            if min_amount is not None and c.amount_claimed<float(min_amount): continue
            if max_amount is not None and c.amount_claimed>float(max_amount): continue
            if min_fraud is not None and c.fraud_score<float(min_fraud): continue
            rows.append(c)
        return sorted(rows,key=lambda c:-c.amount_claimed)
    def policyholders(self, query="", region=None):
        q=str(query).lower().strip(); rows=[]
        for h in self.repo.all("policyholders"):
            if q and q not in f"{h.full_name} {h.email} {h.region}".lower(): continue
            if region and h.region!=str(region).lower(): continue
            rows.append(h)
        return rows
    def policies(self, query="", status=None):
        q=str(query).lower().strip(); rows=[]
        for p in self.repo.all("policies"):
            if q and q not in f"{p.id} {p.policy_type} {p.region}".lower(): continue
            if status and p.status!=str(status).lower(): continue
            rows.append(p)
        return rows
