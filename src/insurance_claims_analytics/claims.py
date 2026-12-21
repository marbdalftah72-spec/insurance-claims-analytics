"""Claim lifecycle service."""
from .errors import CoverageError, ValidationError
from .models import Claim, Note, Adjuster
from .utils import new_id, money, today_iso
from .validation import validate_claim, validate_nonnegative_amount

class ClaimService:
    def __init__(self, repo, workflow=None, fraud=None, audit=None, notifications=None):
        self.repo=repo; self.workflow=workflow; self.fraud=fraud
        self.audit=audit; self.notifications=notifications
    def file_claim(self, policy_id, claim_type, amount_claimed, incident_date, filed_date,
                   description, severity="medium", region=None, claim_id=None, policyholder_id=None):
        policy=self.repo.get("policies",policy_id)
        holder_id=policyholder_id or policy.policyholder_id
        data=validate_claim({"policy_id":policy_id,"policyholder_id":holder_id,"claim_type":claim_type,
            "amount_claimed":amount_claimed,"incident_date":incident_date,"filed_date":filed_date,
            "description":description,"severity":severity})
        if data["amount_claimed"]>policy.coverage_limit:
            raise CoverageError("amount_claimed exceeds coverage_limit")
        claim=Claim(id=claim_id or new_id("claim"),region=str(region or policy.region).lower(),**data)
        self.repo.add("claims",claim)
        if self.fraud: self.fraud.score(claim)
        if self.audit: self.audit.record("claim",claim.id,"filed",details=claim.claim_type)
        if self.notifications:
            holder=self.repo.find("policyholders",holder_id)
            if holder:
                self.notifications.send(holder.email,"Claim filed",f"Claim {claim.id} is now filed.")
        return claim
    def get(self, claim_id): return self.repo.get("claims",claim_id)
    def list(self, status=None, claim_type=None, region=None, policyholder_id=None, adjuster_id=None):
        rows=self.repo.all("claims")
        if status: rows=[r for r in rows if r.status==str(status).lower()]
        if claim_type: rows=[r for r in rows if r.claim_type==str(claim_type).lower()]
        if region: rows=[r for r in rows if r.region==str(region).lower()]
        if policyholder_id: rows=[r for r in rows if r.policyholder_id==policyholder_id]
        if adjuster_id: rows=[r for r in rows if r.adjuster_id==adjuster_id]
        return sorted(rows,key=lambda r:(r.filed_date,r.id))
    def transition(self, claim_id, target, actor="system"):
        claim=self.get(claim_id)
        if self.workflow:
            self.workflow.transition(claim,target)
        else:
            claim.status=str(target).lower()
        if self.audit: self.audit.record("claim",claim.id,f"status:{claim.status}",actor=actor)
        return claim
    def approve(self, claim_id, amount=None, actor="system"):
        claim=self.get(claim_id)
        approved=claim.amount_claimed if amount is None else validate_nonnegative_amount(amount,"amount_approved")
        if approved>claim.amount_claimed:
            raise ValidationError("approved amount cannot exceed claimed amount")
        # move through review if needed so the state machine stays honest
        if claim.status=="filed":
            self.transition(claim_id,"under_review",actor=actor)
        claim.amount_approved=money(approved)
        target="approved" if approved>=claim.amount_claimed else "partially_approved"
        return self.transition(claim_id,target,actor=actor)
    def deny(self, claim_id, actor="system"):
        claim=self.get(claim_id)
        if claim.status=="filed":
            self.transition(claim_id,"under_review",actor=actor)
        claim.amount_approved=0.0
        return self.transition(claim_id,"denied",actor=actor)
    def settle(self, claim_id, actor="system"):
        return self.transition(claim_id,"settled",actor=actor)
    def reopen(self, claim_id, actor="system"):
        return self.transition(claim_id,"reopened",actor=actor)
    def add_adjuster(self, full_name, specialization="general", region="unknown", capacity=25, adjuster_id=None):
        adj=Adjuster(id=adjuster_id or new_id("adjuster"),full_name=full_name,
                     specialization=specialization,region=str(region).lower(),capacity=int(capacity))
        return self.repo.add("adjusters",adj)
    def assign_adjuster(self, claim_id, adjuster_id=None):
        claim=self.get(claim_id)
        if adjuster_id:
            adj=self.repo.get("adjusters",adjuster_id)
        else:
            candidates=[a for a in self.repo.all("adjusters") if a.available]
            if not candidates:
                raise ValidationError("no adjuster with available capacity")
            candidates.sort(key=lambda a:(0 if a.specialization==claim.claim_type else 1,
                                         0 if a.region==claim.region else 1,a.load_ratio))
            adj=candidates[0]
        if claim.adjuster_id and claim.adjuster_id!=adj.id:
            old=self.repo.find("adjusters",claim.adjuster_id)
            if old and old.active_cases>0: old.active_cases-=1
        if claim.adjuster_id!=adj.id:
            adj.active_cases+=1
        claim.adjuster_id=adj.id
        if self.audit: self.audit.record("claim",claim.id,f"assigned:{adj.id}")
        return claim
    def add_note(self, claim_id, author, body, created_on=None):
        self.get(claim_id)
        if len(str(body).strip())<2:
            raise ValidationError("note body is too short")
        note=Note(id=new_id("note"),claim_id=claim_id,author=author,body=body,created_on=created_on or today_iso())
        return self.repo.add("notes",note)
    def notes_for(self, claim_id):
        return [n for n in self.repo.all("notes") if n.claim_id==claim_id]
    def open_claims(self):
        return [c for c in self.repo.all("claims") if c.is_open]
