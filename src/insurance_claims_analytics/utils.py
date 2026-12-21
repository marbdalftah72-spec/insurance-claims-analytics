"""Shared utility helpers (stdlib only)."""
from __future__ import annotations
import hashlib, re, uuid
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP

def new_id(prefix="id"):
    return f"{prefix}_{uuid.uuid4().hex[:12]}"

def today_iso():
    return date.today().isoformat()

def parse_date(value):
    """Parse YYYY-MM-DD into date; accept date objects unchanged."""
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, str):
        return date.fromisoformat(value.strip())
    raise ValueError(f"invalid date: {value!r}")

def days_between(start, end):
    return (parse_date(end) - parse_date(start)).days

def add_days(value, days):
    return (parse_date(value) + timedelta(days=int(days))).isoformat()

def money(value):
    """Round to cents using Decimal half-up."""
    return float(Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

def pct(part, whole):
    if not whole:
        return 0.0
    return round(100.0 * float(part) / float(whole), 2)

def ratio(part, whole):
    if not whole:
        return 0.0
    return round(float(part) / float(whole), 4)

def slugify(text):
    text = re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")
    return text or "item"

def checksum(text):
    return hashlib.sha256(str(text).encode("utf-8")).hexdigest()

def clamp(value, low, high):
    return max(low, min(high, value))

def month_key(value):
    d = parse_date(value)
    return f"{d.year:04d}-{d.month:02d}"

def quarter_key(value):
    d = parse_date(value)
    return f"{d.year:04d}-Q{((d.month - 1)//3)+1}"

def safe_div(a, b, default=0.0):
    return float(a)/float(b) if b else default

def mean(values):
    vals=list(values)
    return round(sum(vals)/len(vals),2) if vals else 0.0

def median(values):
    vals=sorted(values)
    if not vals:
        return 0.0
    mid=len(vals)//2
    if len(vals)%2:
        return float(vals[mid])
    return round((vals[mid-1]+vals[mid])/2,2)

def percentile(values, p):
    vals=sorted(values)
    if not vals:
        return 0.0
    if p<=0:
        return float(vals[0])
    if p>=100:
        return float(vals[-1])
    idx=int(round((p/100)*(len(vals)-1)))
    return float(vals[idx])
