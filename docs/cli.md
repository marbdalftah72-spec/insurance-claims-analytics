# CLI reference

```bash
PYTHONPATH=src python3 -m insurance_claims_analytics <command>
# or, after installation: insurance-claims <command>
```

| Command | Output |
|---|---|
| `demo` | Demo portfolio summary as JSON |
| `stats` | Summary plus KPIs as JSON |
| `report [--format markdown\|json\|html\|text]` | Full analytics report |
| `search <query> [--min-amount N]` | Matching demo claims as JSON |
| `export [--format csv\|json]` | Demo claims export |
| `premium <type> <coverage> [--region R] [--risk-tier T] [--deductible D]` | Estimated premium |
| `fraud` | Claims ranked by fraud score with flags and band |
| `health` | Status and entity counts |

Exit code is `0` on success and `2` on a domain error.
