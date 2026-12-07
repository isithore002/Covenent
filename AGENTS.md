# Covenant repository instructions

- Read [the project specification](docs/PROJECT_SPEC.md), [the Phase 1 test matrix](reports/phase1/TEST_MATRIX.md), and the [Phase 0 feasibility report](reports/feasibility/PHASE_0_REPORT.md) before protocol changes.
- Use Gno for chain logic. Match canonical paths to `gnomod.toml` and use the pinned release from [the README](README.md).
- Keep host state private. Authenticate immediate callers with VM-provided realm context. Return bounded values. The host owns registration approval, eligibility, freshness, proposals, receipts, and its ledger. Keep external strategy implementations out of the protected commit path.
- Run Gno formatting, lint, and tests, plus signed loopback checks for realm changes. Keep rollback fault injection in temporary test source. Preserve the Phase 0 checkpoint, runner, report, and original transaction evidence.
- Public testnet signing and broadcasting require explicit user authorization. Use isolated development keys on loopback only.
