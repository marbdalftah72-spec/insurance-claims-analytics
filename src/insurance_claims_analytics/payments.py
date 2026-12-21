"""Payments and reserves."""
from .errors import ValidationError
from .models import Payment
from .utils import new_id, money
from .validation import validate_payment

class PaymentService:
    def __init__(self, repo, audit=None):
        self.repo=repo; self.audit=audit
    def record(self, claim_id, amount, payment_date, method="bank_transfer", reference="", payment_id=None):
        claim=self.repo.get("claims",claim_id)
        data=validate_payment({"claim_id":claim_id,"amount":amount,"payment_date":payment_date})
        if self.paid_for_claim(claim_id)+data["amount"]>max(claim.amount_approved,claim.amount_claimed):
            raise ValidationError("payments would exceed approved/claimed amount")
        payment=Payment(id=payment_id or new_id("pay"),method=method,reference=reference,**data)
        self.repo.add("payments",payment)
        if self.audit: self.audit.record("payment",payment.id,"recorded",details=claim_id)
        return payment
    def list(self, claim_id=None):
        rows=self.repo.all("payments")
        if claim_id: rows=[r for r in rows if r.claim_id==claim_id]
        return sorted(rows,key=lambda r:r.payment_date)
    def paid_for_claim(self, claim_id):
        return money(sum(p.amount for p in self.list(claim_id)))
    def total_paid(self):
        return money(sum(p.amount for p in self.repo.all("payments")))
    def reserve_for_claim(self, claim_id):
        claim=self.repo.get("claims",claim_id)
        basis=claim.amount_approved if claim.amount_approved else claim.amount_claimed
        return money(max(0.0,basis-self.paid_for_claim(claim_id)))
    def total_reserve(self):
        return money(sum(self.reserve_for_claim(c.id) for c in self.repo.all("claims") if c.is_open or c.amount_approved))
    def by_method(self):
        out={}
        for p in self.repo.all("payments"):
            out[p.method]=money(out.get(p.method,0)+p.amount)
        return out
