# Phase 0 invariants and evidence

The evidence column identifies the available checks for the prototype. The [report](../reports/feasibility/PHASE_0_REPORT.md) records the observed results.

| ID | Invariant | Phase 0 evidence and limits |
| --- | --- | --- |
| I1 | Credits committed for a round stay within its available budget. | Policy tests and signed `40 + 61` rejection on a budget of `100`. |
| I2 | Each committed allocation uses a positive, bounded integer amount. | Policy tests for zero, minimum signed value, and a valid maximum-budget allocation. |
| I3 | Recipients belong to the host’s eligibility set. | Policy test for an ineligible address and signed snapshot value-copy check. |
| I4 | Per-recipient credits are at most the floor of budget times maximum basis points divided by 10,000. | Policy tests with a cap of 6,000 BPS. |
| I5 | Each recipient appears at most once. | Policy test for a repeated recipient. |
| I6 | Execute accepts only the intended round and current round, policy, and registration revisions. | Unit tests for each snapshot field, signed stale-policy and stale-registration checks. |
| I7 | A round and its committed proposal execute at most once. | Signed replay and competing-proposal checks. |
| I8 | External strategies lack direct authority over protected host state and administrative entry points. | Signed direct and realm-mediated authorization tests and a snapshot-copy test. |
| I9 | Rejected execution yields zero ledger changes. | Unit tests for zero outputs on failure and exact round-state comparisons on-chain. Mid-write fault injection is deferred. |
| I10 | Only the direct administrator can approve or revoke. | Signed denied approval, admin approval and revocation, and unapproved submission checks. |
| I11 | Integer operations stay in range. | Bounded budget and basis-point multiplication, subtraction after checks, revision ceilings, plus signed integer extreme inputs in unit tests. |
| I12 | Proposals, contributors, realm paths, iteration, and persistent state growth are bounded. | Fixed arrays and path bounds in code, invalid allocation-count tests. Registry and proposal saturation limits require further testing. |
| I13 | The exact validated proposal is used for commitment. | Signed readback of pending and committed payload, receipt and ledger compared to the same allocation. |
| I14 | Relevant administrative changes invalidate outstanding proposals. | Signed policy update, revocation, and reapproval checks. Budget and eligibility remain fixed per Phase 0 round. |
