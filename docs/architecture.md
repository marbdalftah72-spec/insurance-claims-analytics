# Architecture

The platform is layered so each subsystem can be tested in isolation:

1. **Domain layer** - `models`, `validation`, `errors`, `utils`, `config`.
   Pure data and rules; no I/O.
2. **Persistence layer** - `storage.Repository` holds every collection in
   memory and snapshots to JSON or SQLite (stdlib `sqlite3`).
3. **Service layer** - `policyholders`, `policies`, `claims`, `payments`.
   Services validate input, mutate the repository, write audit events, and
   queue notifications.
4. **Intelligence layer** - `fraud` (explainable rule scoring), `risk`
   (holder scores and tiers), `workflow` (state machine + SLA).
5. **Insight layer** - `analytics`, `metrics`, `search`, `reporting`,
   `exporters`, `importers`.
6. **Interface layer** - `api.InsuranceClaimsAPI` facade and the `cli`
   argparse front end. Both are thin wrappers over the same services, so
   behaviour is identical whichever entry point is used.

Data flow for filing a claim: CLI/API -> `ClaimService.file_claim` ->
validation -> coverage check -> repository insert -> fraud scoring ->
audit event -> notification to the policyholder.
