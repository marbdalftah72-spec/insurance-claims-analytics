"""Import claims from CSV / JSON text through the claim service."""
import csv, io, json
from .errors import ValidationError

def import_claims_json(api, text):
    try:
        rows=json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValidationError(f"invalid JSON: {exc}") from exc
    if isinstance(rows,dict):
        rows=rows.get("claims",[])
    created=[]
    for row in rows:
        created.append(api.file_claim(
            policy_id=row["policy_id"],claim_type=row["claim_type"],
            amount_claimed=float(row["amount_claimed"]),incident_date=row["incident_date"],
            filed_date=row["filed_date"],description=row.get("description","Imported claim"),
            severity=row.get("severity","medium"),region=row.get("region")))
    return created

def import_claims_csv(api, text):
    reader=csv.DictReader(io.StringIO(text))
    created=[]
    for row in reader:
        created.append(api.file_claim(
            policy_id=row["policy_id"],claim_type=row["claim_type"],
            amount_claimed=float(row["amount_claimed"]),incident_date=row["incident_date"],
            filed_date=row["filed_date"],description=row.get("description") or "Imported claim",
            severity=row.get("severity") or "medium",region=row.get("region") or None))
    return created
