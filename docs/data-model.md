# Data model

- **Policyholder** - id, full_name, email, region, joined_on, risk_tier, is_active
- **Policy** - id, policyholder_id, policy_type, premium, deductible,
  coverage_limit, start_date, end_date, status, region
- **Claim** - id, policy_id, policyholder_id, claim_type, amount_claimed,
  amount_approved, incident_date, filed_date, description, region, status,
  severity, adjuster_id, fraud_score, flags
- **Payment** - id, claim_id, amount, payment_date, method, reference
- **Adjuster** - id, full_name, specialization, region, capacity, active_cases
- **Note** - id, claim_id, author, body, created_on
- **AuditEvent** - id, entity_type, entity_id, action, actor, created_on, details
- **Notification** - id, recipient, subject, body, channel, is_read, created_on

Claim statuses: draft, filed, under_review, investigating, approved,
partially_approved, denied, settled, closed, reopened. Legal moves between
them are defined in `workflow.TRANSITIONS`.

Claim types: auto, home, health, life, travel, commercial, liability, other.
Severities: low, medium, high, critical.
