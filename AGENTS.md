# Covenant repository instructions

- Read [the project specification](docs/PROJECT_SPEC.md) and [the latest feasibility evidence](reports/feasibility/PHASE_0_REPORT.md) before changing the protocol. Phase 1 requires an explicit request after review of the Phase 0 evidence.
- Use Gno for chain logic. Match canonical paths to each `gnomod.toml`. Use the Onyx-compatible release and Gno root pinned in [the README](README.md).
- The host owns registration approval, eligibility, revisions, proposal storage, and the ledger. Use VM-derived immediate caller identity at crossings. Keep implementations of external strategies out of the host import graph and out of the commit call stack.
- Share value data at realm boundaries. Keep protected references and realm capabilities private. Validate from current host state before writing ledger entries.
- Use Gno lint and tests for package changes. For realm changes, run the signed local-chain feasibility checks and record results, including transaction failures, from observed output.
- Keep public testnet signing and broadcasting behind explicit user authorization. Development credentials belong on loopback fixtures.
