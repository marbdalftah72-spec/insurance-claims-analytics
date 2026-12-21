"""Input validation rules."""
from __future__ import annotations
import re
from .errors import ValidationError
from .models import ClaimType, Severity, PolicyStatus
from .utils import parse_date

EMAIL_RE=re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

def require(condition, message):
    if not condition:
        raise ValidationError(message)
    return True

def validate_email(email):
    require(isinstance(email,str) and bool(EMAIL_RE.match(email.strip())), f"invalid email: {email!r}")
    return email.strip().lower()

def validate_name(name, field="full_name"):
    require(isinstance(name,str) and len(name.strip())>=2, f"{field} must be at least 2 characters")
    return name.strip()

def validate_positive_amount(value, field="amount"):
    try:
        amount=float(value)
    except (TypeError,ValueError):
        raise ValidationError(f"{field} must be numeric")
    require(amount>0, f"{field} must be positive")
    return round(amount,2)

def validate_nonnegative_amount(value, field="amount"):
    try:
        amount=float(value)
    except (TypeError,ValueError):
        raise ValidationError(f"{field} must be numeric")
    require(amount>=0, f"{field} must not be negative")
    return round(amount,2)

def validate_date_order(start, end, start_name="start_date", end_name="end_date"):
    try:
        s=parse_date(start); e=parse_date(end)
    except Exception:
        raise ValidationError("dates must use YYYY-MM-DD format")
    require(e>=s, f"{end_name} must be on or after {start_name}")
    return True

def validate_policyholder(data):
    out=dict(data)
    out["full_name"]=validate_name(out.get("full_name",""))
    out["email"]=validate_email(out.get("email",""))
    if out.get("joined_on"):
        validate_date_order(out["joined_on"], out["joined_on"])
    return out

def validate_policy(data):
    out=dict(data)
    require(bool(out.get("policyholder_id")), "policyholder_id is required")
    require(str(out.get("policy_type","")).lower() in {c.value for c in ClaimType}, "unknown policy_type")
    out["premium"]=validate_positive_amount(out.get("premium"),"premium")
    out["deductible"]=validate_nonnegative_amount(out.get("deductible",0),"deductible")
    out["coverage_limit"]=validate_positive_amount(out.get("coverage_limit"),"coverage_limit")
    require(out["deductible"] < out["coverage_limit"], "deductible must be below coverage_limit")
    validate_date_order(out["start_date"], out["end_date"])
    if out.get("status"):
        require(str(out["status"]).lower() in {s.value for s in PolicyStatus}, "unknown policy status")
    return out

def validate_claim(data):
    out=dict(data)
    require(bool(out.get("policy_id")), "policy_id is required")
    require(bool(out.get("policyholder_id")), "policyholder_id is required")
    require(str(out.get("claim_type","")).lower() in {c.value for c in ClaimType}, "unknown claim_type")
    out["amount_claimed"]=validate_positive_amount(out.get("amount_claimed"),"amount_claimed")
    if out.get("amount_approved") is not None:
        out["amount_approved"]=validate_nonnegative_amount(out["amount_approved"],"amount_approved")
        require(out["amount_approved"]<=out["amount_claimed"], "amount_approved cannot exceed amount_claimed")
    validate_date_order(out["incident_date"], out["filed_date"], "incident_date", "filed_date")
    if out.get("severity"):
        require(str(out["severity"]).lower() in {s.value for s in Severity}, "unknown severity")
    require(len(str(out.get("description","")).strip())>=3, "description must be at least 3 characters")
    return out

def validate_payment(data):
    out=dict(data)
    require(bool(out.get("claim_id")), "claim_id is required")
    out["amount"]=validate_positive_amount(out.get("amount"),"amount")
    validate_date_order(out["payment_date"], out["payment_date"])
    return out
