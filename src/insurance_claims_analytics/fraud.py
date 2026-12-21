"""Rule-based fraud scoring."""
from .utils import days_between, clamp

KEYWORDS=("cash only","no receipt","urgent wire","gift card","duplicate invoice","staged")

class FraudEngine:
    def __init__(self, repo, settings=None):
        self.repo=repo; self.settings=settings
    def score(self, claim):
        """Return (score 0-100, flags) and store them on the claim."""
        score=0.0; flags=[]
        policy=self.repo.find("policies",claim.policy_id)
        if policy:
            if claim.amount_claimed > 0.9*policy.coverage_limit:
                score+=25; flags.append("near_coverage_limit")
            elif claim.amount_claimed > 0.5*policy.coverage_limit:
                score+=12; flags.append("high_relative_to_coverage")
            try:
                gap=days_between(policy.start_date,claim.incident_date)
                if 0 <= gap <= 14:
                    score+=20; flags.append("incident_soon_after_policy_start")
            except Exception:
                pass
        prior=[c for c in self.repo.all("claims") if c.policyholder_id==claim.policyholder_id and c.id!=claim.id]
        if len(prior)>=4:
            score+=20; flags.append("frequent_claimant")
        elif len(prior)>=2:
            score+=10; flags.append("repeat_claimant")
        if claim.amount_claimed>=1000 and float(claim.amount_claimed)%1000==0:
            score+=8; flags.append("round_amount")
        desc=str(claim.description).lower()
        for word in KEYWORDS:
            if word in desc:
                score+=15; flags.append("suspicious_keyword"); break
        try:
            lag=days_between(claim.incident_date,claim.filed_date)
            if lag>180:
                score+=10; flags.append("late_filing")
            elif lag==0 and claim.severity=="critical":
                score+=5; flags.append("immediate_critical_filing")
        except Exception:
            pass
        if claim.severity=="critical" and claim.amount_claimed<500:
            score+=10; flags.append("severity_amount_mismatch")
        score=round(clamp(score,0,100),2)
        claim.fraud_score=score; claim.flags=flags
        return score,flags
    def band(self, score):
        investigate=self.settings.fraud_investigate_threshold if self.settings else 80
        review=self.settings.fraud_review_threshold if self.settings else 60
        if score>=investigate: return "investigate"
        if score>=review: return "review"
        if score>=30: return "monitor"
        return "clear"
    def score_all(self):
        return {c.id:self.score(c)[0] for c in self.repo.all("claims")}
    def flagged(self, threshold=60):
        return [c for c in self.repo.all("claims") if c.fraud_score>=threshold]
