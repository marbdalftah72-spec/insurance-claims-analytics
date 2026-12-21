"""Compliance and data-quality checks over the portfolio."""

class ComplianceEngine:
    def __init__(self, repo, workflow=None):
        self.repo=repo; self.workflow=workflow
    def checks(self, as_of=None):
        issues=[]
        for claim in self.repo.all("claims"):
            policy=self.repo.find("policies",claim.policy_id)
            if policy is None:
                issues.append({"claim_id":claim.id,"issue":"missing_policy"})
                continue
            if claim.amount_claimed>policy.coverage_limit:
                issues.append({"claim_id":claim.id,"issue":"over_coverage_limit"})
            if claim.amount_approved>claim.amount_claimed:
                issues.append({"claim_id":claim.id,"issue":"approved_exceeds_claimed"})
            if claim.is_open and not claim.adjuster_id and claim.severity in ("high","critical"):
                issues.append({"claim_id":claim.id,"issue":"high_severity_unassigned"})
            if as_of and self.workflow and self.workflow.is_overdue(claim,as_of):
                issues.append({"claim_id":claim.id,"issue":"sla_overdue"})
            if claim.fraud_score>=80 and claim.status not in ("investigating","denied","closed"):
                issues.append({"claim_id":claim.id,"issue":"high_fraud_not_investigating"})
        for policy in self.repo.all("policies"):
            if self.repo.find("policyholders",policy.policyholder_id) is None:
                issues.append({"policy_id":policy.id,"issue":"missing_policyholder"})
        return issues
    def summary(self, as_of=None):
        issues=self.checks(as_of)
        by_issue={}
        for row in issues:
            by_issue[row["issue"]]=by_issue.get(row["issue"],0)+1
        return {"total_issues":len(issues),"by_issue":by_issue,"issues":issues}
    def is_clean(self, as_of=None):
        return len(self.checks(as_of))==0
