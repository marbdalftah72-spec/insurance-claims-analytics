"""API-like facade: one object exposing every subsystem."""
from __future__ import annotations
from .analytics import AnalyticsEngine
from .audit import AuditLog
from .claims import ClaimService
from .compliance import ComplianceEngine
from .forecasting import ForecastEngine
from .segmentation import SegmentationEngine
from .config import Settings
from .fraud import FraudEngine
from .metrics import MetricsEngine
from .notifications import NotificationQueue
from .payments import PaymentService
from .policies import PolicyService
from .policyholders import PolicyholderService
from .reporting import ReportBuilder
from .risk import RiskEngine
from .search import SearchEngine
from .storage import Repository
from .workflow import WorkflowEngine
from . import exporters, importers

class InsuranceClaimsAPI:
    """Facade used by the CLI, examples, and tests.

    Example:
        api = InsuranceClaimsAPI.demo()
        print(api.summary())
        print(api.report_markdown())
    """
    def __init__(self, repo=None, settings=None):
        self.repo=repo or Repository()
        self.settings=settings or Settings()
        self.audit=AuditLog(self.repo)
        self.notifications=NotificationQueue(self.repo)
        self.workflow=WorkflowEngine(self.settings)
        self.fraud=FraudEngine(self.repo,self.settings)
        self.risk=RiskEngine(self.repo,self.settings)
        self.policyholders=PolicyholderService(self.repo,self.audit)
        self.policies=PolicyService(self.repo,self.settings,self.audit)
        self.claims=ClaimService(self.repo,self.workflow,self.fraud,self.audit,self.notifications)
        self.payments=PaymentService(self.repo,self.audit)
        self.analytics=AnalyticsEngine(self.repo)
        self.metrics=MetricsEngine(self.repo,self.workflow)
        self.search=SearchEngine(self.repo)
        self.reports=ReportBuilder(self.analytics,self.metrics)
        self.forecasting=ForecastEngine(self.analytics)
        self.segmentation=SegmentationEngine(self.repo)
        self.compliance=ComplianceEngine(self.repo,self.workflow)
    # -- convenience wrappers -------------------------------------------------
    def add_policyholder(self, *a, **kw): return self.policyholders.create(*a,**kw)
    def add_policy(self, *a, **kw): return self.policies.create(*a,**kw)
    def file_claim(self, *a, **kw): return self.claims.file_claim(*a,**kw)
    def add_adjuster(self, *a, **kw): return self.claims.add_adjuster(*a,**kw)
    def summary(self): return self.analytics.summary()
    def kpis(self, as_of=None): return self.metrics.kpis(as_of)
    def report_markdown(self): return self.reports.markdown()
    def report_json(self): return self.reports.json_report()
    def report_html(self): return self.reports.html()
    def export_claims_csv(self): return exporters.claims_to_csv(self.repo.all("claims"))
    def export_claims_json(self): return exporters.claims_to_json(self.repo.all("claims"))
    def import_claims_json(self, text): return importers.import_claims_json(self,text)
    def import_claims_csv(self, text): return importers.import_claims_csv(self,text)
    def save_json(self, path): return self.repo.save_json(path)
    def save_sqlite(self, path): return self.repo.save_sqlite(path)
    @classmethod
    def load_json(cls, path, settings=None):
        return cls(repo=Repository.load_json(path),settings=settings)
    @classmethod
    def load_sqlite(cls, path, settings=None):
        return cls(repo=Repository.load_sqlite(path),settings=settings)
    def health(self):
        return {"status":"ok","counts":self.repo.counts(),"currency":self.settings.currency}
    @classmethod
    def demo(cls):
        """Deterministic demo portfolio used by CLI, docs, and tests."""
        api=cls()
        ada=api.add_policyholder("Ada Lovelace","ada@example.com",region="north",joined_on="2023-01-15",holder_id="holder_ada")
        alan=api.add_policyholder("Alan Turing","alan@example.com",region="south",joined_on="2023-03-01",holder_id="holder_alan")
        grace=api.add_policyholder("Grace Hopper","grace@example.com",region="east",joined_on="2022-06-20",holder_id="holder_grace")
        p1=api.add_policy(ada.id,"auto",premium=1200,deductible=500,coverage_limit=50000,
                          start_date="2024-01-01",end_date="2024-12-31",region="north",policy_id="policy_auto_ada")
        p2=api.add_policy(alan.id,"home",premium=900,deductible=1000,coverage_limit=200000,
                          start_date="2024-01-01",end_date="2024-12-31",region="south",policy_id="policy_home_alan")
        p3=api.add_policy(grace.id,"travel",premium=300,deductible=100,coverage_limit=20000,
                          start_date="2024-01-01",end_date="2024-12-31",region="east",policy_id="policy_travel_grace")
        p4=api.add_policy(ada.id,"home",premium=1100,deductible=750,coverage_limit=150000,
                          start_date="2024-01-01",end_date="2024-12-31",region="north",policy_id="policy_home_ada")
        api.add_adjuster("Maya Chen",specialization="auto",region="north",adjuster_id="adjuster_maya")
        api.add_adjuster("Omar Farouk",specialization="home",region="south",adjuster_id="adjuster_omar")
        c1=api.file_claim(p1.id,"auto",4200,"2024-02-10","2024-02-12","Rear collision repair estimate",severity="medium",claim_id="claim_001")
        c2=api.file_claim(p2.id,"home",18500,"2024-03-05","2024-03-09","Water damage to kitchen floor",severity="high",claim_id="claim_002")
        c3=api.file_claim(p3.id,"travel",950,"2024-04-01","2024-04-03","Cancelled trip and hotel fees",severity="low",claim_id="claim_003")
        c4=api.file_claim(p4.id,"home",7600,"2024-05-18","2024-05-20","Storm damage to roof tiles",severity="medium",claim_id="claim_004")
        c5=api.file_claim(p1.id,"auto",49000,"2024-01-05","2024-01-06","Total loss reported, no receipt, cash only",severity="critical",claim_id="claim_005")
        api.claims.assign_adjuster(c1.id)
        api.claims.assign_adjuster(c2.id)
        api.claims.approve(c1.id,3800)
        api.claims.approve(c3.id)
        api.claims.transition(c4.id,"under_review")
        api.claims.transition(c5.id,"investigating")
        api.payments.record(c1.id,3800,"2024-02-20",reference="PAY-001")
        api.payments.record(c3.id,950,"2024-04-10",reference="PAY-002")
        api.claims.settle(c1.id)
        api.claims.add_note(c2.id,"adjuster_omar","Photos received; contractor estimate pending.","2024-03-11")
        return api
