# Fraud and risk rules

## Fraud scoring (0-100, explainable flags)

| Signal | Points | Flag |
|---|---:|---|
| Claimed > 90% of coverage limit | 25 | `near_coverage_limit` |
| Claimed > 50% of coverage limit | 12 | `high_relative_to_coverage` |
| Incident within 14 days of policy start | 20 | `incident_soon_after_policy_start` |
| 4+ prior claims by holder | 20 | `frequent_claimant` |
| 2+ prior claims by holder | 10 | `repeat_claimant` |
| Round amount (multiple of 1000) | 8 | `round_amount` |
| Suspicious phrase in description | 15 | `suspicious_keyword` |
| Filed more than 180 days after incident | 10 | `late_filing` |
| Critical severity with tiny amount | 10 | `severity_amount_mismatch` |

Bands: `clear` (<30), `monitor` (30-59), `review` (60-79),
`investigate` (80+). Thresholds are configurable in `Settings`.

## Risk scoring

Holder score starts at 20, adds 8 per claim (capped), 10 per high-fraud
claim, 5 per high/critical severity claim, and a volume bonus. Tiers:
preferred (<=25), standard, elevated (55+), high (75+). Premium adjustment
multipliers range from 0.9 (preferred) to 1.6 (high).
