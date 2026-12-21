"""Export claims and summaries to CSV / JSON text."""
import csv, io, json

CLAIM_FIELDS=["id","policy_id","policyholder_id","claim_type","amount_claimed","amount_approved",
              "incident_date","filed_date","status","severity","region","adjuster_id","fraud_score"]

def claims_to_csv(claims):
    buf=io.StringIO(); writer=csv.DictWriter(buf,fieldnames=CLAIM_FIELDS,extrasaction="ignore")
    writer.writeheader()
    for c in claims:
        row=c.to_dict() if hasattr(c,"to_dict") else dict(c)
        writer.writerow({k:row.get(k,"") for k in CLAIM_FIELDS})
    return buf.getvalue()

def claims_to_json(claims, indent=2):
    rows=[c.to_dict() if hasattr(c,"to_dict") else dict(c) for c in claims]
    return json.dumps(rows,indent=indent,sort_keys=True)

def summary_to_json(summary, indent=2):
    return json.dumps(summary,indent=indent,sort_keys=True)

def write_text(path, text):
    from pathlib import Path
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    Path(path).write_text(text,encoding="utf-8")
    return str(path)
