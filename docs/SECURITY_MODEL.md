# Phase 0 security model

The rewards host owns approval, eligibility, budgets, proposal storage, the ledger, and receipts. The trusted administrator is the account that deployed the host. An approved extension can submit bounded proposal data. Its allocation output is still subject to host validation at execution.

## Authority at crossings

The host captures the deployer with `unsafe.PreviousRealm().Address()` during package initialization. Administrator operations check the immediate caller from `cur.Previous()` and require a direct user call matching the stored address. Strategy entry points authenticate the preceding realm as a deployed `gno.land/r/` path with the corresponding package-derived address. Registration and submission take no claimed strategy identity. [Pinned Gno interrealm specification](https://github.com/gnolang/gno/blob/296f29ac3a70e2110bdc84c0975aa43625b31132/docs/resources/gno-interrealm-v2.md)

## Data and effects

Snapshots and transitions use value fields and fixed-size arrays. A strategy receives a copy of round eligibility. Proposal storage is private, and `Execute` validates the stored proposal using the current snapshot. The validate-and-commit call path invokes repository-owned pure validation and writes host state only after it succeeds. [Gno security guide](https://docs.gno.land/resources/gno-security-guide/)

A validation rejection is a successful transaction with a `REJECTED` receipt and zero committed credits. An aborted transaction can pay fees and appear in the chain’s transaction history. Its application state writes and any attempted receipt are rolled back by the transaction boundary.

An approved strategy can occupy the available proposal slots. A registered realm can occupy an unapproved registry slot. Admission quotas, eviction, upgrade governance, key rotation, measured gas limits, and capacity recovery need Phase 1 or Phase 2 design and testing. The evidence applies to the local fixtures and pinned release. See [the invariant evidence](INVARIANTS.md) and [the feasibility report](../reports/feasibility/PHASE_0_REPORT.md).
