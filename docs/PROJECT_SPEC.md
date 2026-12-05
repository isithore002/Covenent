# Covenant project specification

Covenant gives independently deployed Gno realms an extension point based on proposed state transitions. The protected host decides which transitions become authoritative. Contributor rewards demonstrate this property using a ledger of non-monetary credits.

## Phase 0 acceptance

- Pin the VM and developer tools against Onyx and document the compatibility evidence.
- Deploy the types, validator, and host to a fresh chain. Deploy the strategies afterward under a separate developer address.
- Authenticate registration and proposal submission from the VM’s immediate caller. Keep strategy approval and execution under direct administrator control.
- Commit a valid proposal, reject invalid and stale proposals, and compare protected state around every rejected execution. Confirm replay protection with signed transactions.
- Run the benign dynamic interface check on a separate chain and decide whether its evidence supports putting callbacks in the commit path.
- Record local commands, transaction hashes, observed bounds, and a GO or NO-GO verdict in the [Phase 0 report](../reports/feasibility/PHASE_0_REPORT.md).

## Later phases

Phase 1 builds the reusable types, policy and SDK, a dedicated strategy registry, a rewards host, and equal, contribution-weighted, and milestone strategies. Phase 2 extends the adversarial tests, storage capacity tests, and rollback evidence. Phase 3 requires user authorization for signing and broadcasting to Onyx. Phase 4 adds a React, TypeScript, Vite, and Adena dashboard that reads confirmed chain state. Phase 5 packages reproducible public documentation, a demo, and a submission.
