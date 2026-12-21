"""Persistence: in-memory repository with JSON and SQLite snapshots."""
from __future__ import annotations
import json, sqlite3
from pathlib import Path
from .errors import PersistenceError, NotFoundError, DuplicateError
from .models import Policyholder, Policy, Claim, Payment, Adjuster, Note, AuditEvent, Notification

COLLECTIONS={
    "policyholders":Policyholder,"policies":Policy,"claims":Claim,"payments":Payment,
    "adjusters":Adjuster,"notes":Note,"audit_events":AuditEvent,"notifications":Notification,
}

class Repository:
    """Holds every entity collection and handles persistence."""
    def __init__(self):
        for name in COLLECTIONS:
            setattr(self,name,{})
    def add(self, collection, entity):
        store=getattr(self,collection)
        if entity.id in store:
            raise DuplicateError(f"{collection} already contains {entity.id}")
        store[entity.id]=entity
        return entity
    def get(self, collection, entity_id):
        store=getattr(self,collection)
        if entity_id not in store:
            raise NotFoundError(f"{collection} not found: {entity_id}")
        return store[entity_id]
    def find(self, collection, entity_id):
        return getattr(self,collection).get(entity_id)
    def remove(self, collection, entity_id):
        store=getattr(self,collection)
        if entity_id not in store:
            raise NotFoundError(f"{collection} not found: {entity_id}")
        return store.pop(entity_id)
    def all(self, collection):
        return list(getattr(self,collection).values())
    def count(self, collection):
        return len(getattr(self,collection))
    def counts(self):
        return {name:self.count(name) for name in COLLECTIONS}
    def clear(self):
        for name in COLLECTIONS:
            getattr(self,name).clear()
    def to_dict(self):
        return {name:[e.to_dict() for e in self.all(name)] for name in COLLECTIONS}
    @classmethod
    def from_dict(cls, data):
        repo=cls()
        for name,model in COLLECTIONS.items():
            for row in (data or {}).get(name,[]):
                entity=model.from_dict(row)
                getattr(repo,name)[entity.id]=entity
        return repo
    def save_json(self, path):
        try:
            Path(path).parent.mkdir(parents=True,exist_ok=True)
            Path(path).write_text(json.dumps(self.to_dict(),indent=2,sort_keys=True),encoding="utf-8")
        except OSError as exc:
            raise PersistenceError(str(exc)) from exc
        return str(path)
    @classmethod
    def load_json(cls, path):
        try:
            data=json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError,json.JSONDecodeError) as exc:
            raise PersistenceError(str(exc)) from exc
        return cls.from_dict(data)
    def save_sqlite(self, path):
        """Store a JSON snapshot per collection in SQLite (stdlib)."""
        Path(path).parent.mkdir(parents=True,exist_ok=True)
        conn=sqlite3.connect(str(path))
        try:
            conn.execute("CREATE TABLE IF NOT EXISTS snapshots (collection TEXT PRIMARY KEY, payload TEXT)")
            for name,rows in self.to_dict().items():
                conn.execute("INSERT OR REPLACE INTO snapshots VALUES (?,?)",(name,json.dumps(rows)))
            conn.commit()
        finally:
            conn.close()
        return str(path)
    @classmethod
    def load_sqlite(cls, path):
        if not Path(path).exists():
            raise PersistenceError(f"database not found: {path}")
        conn=sqlite3.connect(str(path))
        try:
            rows=dict(conn.execute("SELECT collection,payload FROM snapshots").fetchall())
        finally:
            conn.close()
        return cls.from_dict({k:json.loads(v) for k,v in rows.items()})
