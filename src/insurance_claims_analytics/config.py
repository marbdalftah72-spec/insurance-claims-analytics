"""Runtime configuration."""
from __future__ import annotations
from dataclasses import dataclass, asdict

@dataclass
class Settings:
    currency: str="USD"
    fraud_review_threshold: float=60.0
    fraud_investigate_threshold: float=80.0
    sla_days: int=30
    high_value_threshold: float=50000.0
    default_adjuster_capacity: int=25
    region_risk: dict=None
    def __post_init__(self):
        if self.region_risk is None:
            self.region_risk={"north":1.05,"south":1.0,"east":1.1,"west":0.95,"central":1.0,"unknown":1.0}
    @classmethod
    def from_dict(cls, data):
        return cls(**{k:v for k,v in (data or {}).items() if k in cls.__dataclass_fields__})
    def to_dict(self):
        return asdict(self)
    def region_factor(self, region):
        return float(self.region_risk.get(str(region).lower(),1.0))
