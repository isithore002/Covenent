# Phase 0 architecture

| Module | Responsibility |
| --- | --- |
| `p/<admin>/covenant/types` | Value-only snapshots, transitions, and allocations |
| `p/<admin>/covenant/policy` | Pure deterministic validation and allocation slot selection |
| `r/<admin>/covenant/rewards` | Protected ledger, rounds, proposal state, registry approvals, and `Render` |
| `r/<developer>/covenant/strategies/equal` | Equal-share proposal using a round snapshot |
| `r/<developer>/covenant/strategies/faulty` | Controlled over-budget proposal and authority checks |

Strategies import the rewards realm’s API. Rewards imports the two pure packages and Gno standard libraries. The `gnowork.toml` allows tooling to resolve canonical imports locally. Independent packages deploy via `addpkg`, so the order in the signed test matches explicit package dependencies.

## Proposal and commitment

1. A deployed strategy calls `Register`. The host records the immediately preceding realm’s path and address with approval disabled.
2. The administrator changes approval. The strategy reads a snapshot, computes its own allocation, and submits a value `Transition`. The host records the current registration revision beside the proposed round revision and policy version.
3. The administrator calls `Execute`. The host checks the round, current approval and registration revision, and the proposal against the current host snapshot. It writes the validated credit slots, remaining budget, new revision, and receipt in the same transaction.
4. A policy rejection finalizes the proposal with a reason code and leaves the round’s protected fields intact. An authorization or replay panic aborts the transaction. A pending competing proposal receives `ROUND_CLOSED` when executed after someone has committed a proposal for its round.

The prototype holds the small registry and the ledger in the same host. There are four append-only slots each for registered strategies and rounds, two contributors per round, and twelve proposals per round. The runner exercises one round. Reclaiming slots and tuning storage costs belong to the later protocol design.
