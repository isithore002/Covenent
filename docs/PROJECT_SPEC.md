# Covenant project specification

Covenant lets independently deployed modules calculate candidate allocations. Hosts own eligibility, budgets, policies, approval, and the ledger. Participant rewards and grants exercise the protocol with non-monetary credits.

## Phase 1

- A global registry authenticates a registered strategy from the preceding deployed realm. Hosts approve exact registration revisions independently.
- A shared validator enforces a bounded credit budget, recipient eligibility, positive amounts, duplicate protection, recipient-amount and recipient-share caps, and explicit full or partial allocation.
- A host persists proposals and executes the exact stored allocation under current host state. A successful commitment terminates the round.
- Equal, contribution-weighted, and milestone strategies consume host snapshot values. Integer rounding is deterministic.
- Rewards and grants keep separate administrators and ledgers. The same allocation can pass one host’s policy and fail the other's.
- Authorized cancellation, pruning, and archival recover bounded slots without reissuing IDs.
- Signed local tests cover freshness, authorization, aliasing, invalid proposals, replay, and rollback after a ledger write.

## Subsequent gates

Phase 2 extends adversarial and resource testing. Phase 3 covers authorized Onyx deployment and public evidence. Phase 4 builds the dashboard on confirmed chain state. Phase 5 packages public documentation, demo, and submission. See the [Phase 0 feasibility record](../reports/feasibility/PHASE_0_REPORT.md) and [Phase 1 evidence](../reports/phase1/PHASE_1_REPORT.md).
