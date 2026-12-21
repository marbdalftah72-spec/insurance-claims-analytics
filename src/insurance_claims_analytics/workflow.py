"""Claim workflow state machine and SLA tracking."""
from .errors import InvalidTransitionError
from .models import ClaimStatus
from .utils import days_between, add_days

TRANSITIONS={
    "draft":{"filed","closed"},
    "filed":{"under_review","investigating","denied","closed"},
    "under_review":{"investigating","approved","partially_approved","denied"},
    "investigating":{"approved","partially_approved","denied","under_review"},
    "approved":{"settled","closed"},
    "partially_approved":{"settled","closed","reopened"},
    "denied":{"reopened","closed"},
    "settled":{"closed","reopened"},
    "closed":{"reopened"},
    "reopened":{"under_review","investigating","approved","denied","closed"},
}

class WorkflowEngine:
    def __init__(self, settings=None):
        self.settings=settings
    def allowed(self, status):
        return sorted(TRANSITIONS.get(str(status).lower(),set()))
    def can_transition(self, current, target):
        return str(target).lower() in TRANSITIONS.get(str(current).lower(),set())
    def transition(self, claim, target):
        target=str(target).lower()
        if target not in {s.value for s in ClaimStatus}:
            raise InvalidTransitionError(f"unknown status: {target}")
        if not self.can_transition(claim.status,target):
            raise InvalidTransitionError(f"cannot move claim from {claim.status} to {target}")
        claim.status=target
        return claim
    def sla_deadline(self, claim):
        days=self.settings.sla_days if self.settings else 30
        return add_days(claim.filed_date,days)
    def age_days(self, claim, as_of):
        return days_between(claim.filed_date,as_of)
    def is_overdue(self, claim, as_of):
        return claim.is_open and self.age_days(claim,as_of) > (self.settings.sla_days if self.settings else 30)
    def overdue_claims(self, claims, as_of):
        return [c for c in claims if self.is_overdue(c,as_of)]
    def escalation_level(self, claim, as_of):
        age=self.age_days(claim,as_of)
        if not claim.is_open: return "none"
        if age>90: return "critical"
        if age>60: return "high"
        if age>30: return "medium"
        return "low"
