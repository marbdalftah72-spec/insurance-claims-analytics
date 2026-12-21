"""Core domain models."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from enum import Enum

class ClaimType(str, Enum):
    AUTO="auto"; HOME="home"; HEALTH="health"; LIFE="life"; TRAVEL="travel"; COMMERCIAL="commercial"; LIABILITY="liability"; OTHER="other"

class ClaimStatus(str, Enum):
    DRAFT="draft"; FILED="filed"; UNDER_REVIEW="under_review"; INVESTIGATING="investigating"
    APPROVED="approved"; PARTIALLY_APPROVED="partially_approved"; DENIED="denied"
    SETTLED="settled"; CLOSED="closed"; REOPENED="reopened"

class PolicyStatus(str, Enum):
    ACTIVE="active"; LAPSED="lapsed"; CANCELLED="cancelled"; EXPIRED="expired"; PENDING="pending"

class Severity(str, Enum):
    LOW="low"; MEDIUM="medium"; HIGH="high"; CRITICAL="critical"

OPEN_STATUSES={ClaimStatus.DRAFT,ClaimStatus.FILED,ClaimStatus.UNDER_REVIEW,ClaimStatus.INVESTIGATING,ClaimStatus.REOPENED}
TERMINAL_STATUSES={ClaimStatus.DENIED,ClaimStatus.SETTLED,ClaimStatus.CLOSED}

def _coerce(enum_cls, value):
    if isinstance(value, enum_cls):
        return value
    return enum_cls(str(value).lower())

@dataclass
class Policyholder:
    id: str; full_name: str; email: str; region: str="unknown"; joined_on: str="2024-01-01"
    risk_tier: str="standard"; is_active: bool=True
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**{k:d[k] for k in cls.__dataclass_fields__ if k in d})

@dataclass
class Policy:
    id: str; policyholder_id: str; policy_type: str; premium: float; deductible: float
    coverage_limit: float; start_date: str; end_date: str; status: str="active"; region: str="unknown"
    def __post_init__(self):
        self.status=_coerce(PolicyStatus,self.status).value
        self.policy_type=str(self.policy_type).lower()
    @property
    def is_active(self): return self.status==PolicyStatus.ACTIVE.value
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**{k:d[k] for k in cls.__dataclass_fields__ if k in d})

@dataclass
class Claim:
    id: str; policy_id: str; policyholder_id: str; claim_type: str; amount_claimed: float
    incident_date: str; filed_date: str; description: str=""; region: str="unknown"
    status: str="filed"; severity: str="medium"; amount_approved: float=0.0
    adjuster_id: str|None=None; fraud_score: float=0.0; flags: list=field(default_factory=list)
    def __post_init__(self):
        self.claim_type=_coerce(ClaimType,self.claim_type).value
        self.status=_coerce(ClaimStatus,self.status).value
        self.severity=_coerce(Severity,self.severity).value
        self.flags=list(self.flags or [])
    @property
    def is_open(self): return ClaimStatus(self.status) in OPEN_STATUSES
    @property
    def is_terminal(self): return ClaimStatus(self.status) in TERMINAL_STATUSES
    @property
    def outstanding(self): return round(max(0.0,float(self.amount_claimed)-float(self.amount_approved)),2)
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**{k:d[k] for k in cls.__dataclass_fields__ if k in d})

@dataclass
class Payment:
    id: str; claim_id: str; amount: float; payment_date: str; method: str="bank_transfer"; reference: str=""
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**{k:d[k] for k in cls.__dataclass_fields__ if k in d})

@dataclass
class Adjuster:
    id: str; full_name: str; specialization: str="general"; region: str="unknown"; capacity: int=25; active_cases: int=0
    @property
    def available(self): return self.active_cases < self.capacity
    @property
    def load_ratio(self): return round(self.active_cases/self.capacity,4) if self.capacity else 0.0
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**{k:d[k] for k in cls.__dataclass_fields__ if k in d})

@dataclass
class Note:
    id: str; claim_id: str; author: str; body: str; created_on: str="2024-01-01"
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**{k:d[k] for k in cls.__dataclass_fields__ if k in d})

@dataclass
class AuditEvent:
    id: str; entity_type: str; entity_id: str; action: str; actor: str="system"; created_on: str="2024-01-01"; details: str=""
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**{k:d[k] for k in cls.__dataclass_fields__ if k in d})

@dataclass
class Notification:
    id: str; recipient: str; subject: str; body: str; channel: str="in_app"; is_read: bool=False; created_on: str="2024-01-01"
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**{k:d[k] for k in cls.__dataclass_fields__ if k in d})
