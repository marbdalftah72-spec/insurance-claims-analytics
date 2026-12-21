"""Audit trail."""
from .models import AuditEvent
from .utils import new_id, today_iso

class AuditLog:
    def __init__(self, repo):
        self.repo=repo
    def record(self, entity_type, entity_id, action, actor="system", details="", created_on=None):
        event=AuditEvent(id=new_id("audit"),entity_type=entity_type,entity_id=entity_id,
                         action=action,actor=actor,created_on=created_on or today_iso(),details=details)
        return self.repo.add("audit_events",event)
    def for_entity(self, entity_id):
        return [e for e in self.repo.all("audit_events") if e.entity_id==entity_id]
    def by_actor(self, actor):
        return [e for e in self.repo.all("audit_events") if e.actor==actor]
    def recent(self, limit=20):
        return self.repo.all("audit_events")[-int(limit):]
