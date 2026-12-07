# Prior art

GnoSwap’s version manager illustrates namespace-scoped registration and runtime switching, and its store illustrates permissioned shared storage. Covenant uses separate proposal and execution transactions. Each consumer owns the ledger and validates the submitted allocation from the caller-authenticated strategy. [GnoSwap version manager](https://gno.land/p/gnoswap/version_manager/v1) · [GnoSwap store](https://gno.land/p/gnoswap/store/v1%24source)

The pinned Gno interrealm specification distinguishes the realm identity reported by runtime APIs from storage authority during a non-crossing call. Covenant’s Phase 0 dispatch fixture observed the host identity inside a benign foreign method. The Phase 1 host relies on authenticated explicit crossings for admission and data-only proposals for execution. [Pinned interrealm specification](https://github.com/gnolang/gno/blob/296f29ac3a70e2110bdc84c0975aa43625b31132/docs/resources/gno-interrealm-v2.md) · [Phase 0 evidence](../reports/feasibility/PHASE_0_REPORT.md)

The allocation SDK uses standard capped proportional allocation and largest-remainder rounding. Snapshot order resolves ties reproducibly. The host independently validates results, so new strategies can implement their own allocation algorithm.
