# ADR 001 — Two-phase commitment

**Status:** Accepted for Phase 0.

Strategies compute against value snapshots and submit proposal data in a transaction. A direct administrator transaction checks the current round, policy, registration revision, and allocation constraints. The host commits the result or records a rejection in that transaction.

This lets a new strategy deploy independently and keeps execution usable even if a strategy realm’s own code later fails. The host must bound proposal storage, invalidate stale work, and record a persistent result when rejecting a proposal without aborting. Executing the stored allocation avoids relying on a second strategy computation.

Dynamic interface registration is an isolated feasibility check. The commit path uses host-owned validation and invokes no strategy-supplied callbacks. See the [feasibility evidence](../../reports/feasibility/PHASE_0_REPORT.md).
