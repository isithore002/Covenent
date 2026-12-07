# Phase 1 test matrix

The final runs passed seven Gno unit functions, one VM filetest, 24 signed protocol groups, two signed rollback groups, and one archived Phase 0 suite. A group can contain several transactions and queries. [All recorded transactions](TRANSACTIONS.tsv)

| Coverage | Layer | Verified assertion |
| --- | --- | --- |
| Phase 0 rewards and isolated interface findings | Archived signed regression | 38 local signed records and original assertions |
| Full and partial allocation, absolute cap and share cap | Gno unit | Stable result and zero prepared credits on failure |
| Empty, malformed, oversize, wrong round and stale fields | Gno unit and signed protocol | Decision codes, no protected state changes |
| Negative, zero, large signed amounts and unsafe BPS | Gno unit and signed protocol | Signed extremes and budget/product bounds reject safely |
| Balance addition overflow | Gno unit | Seeded max balance yields `ERR_OVERFLOW` with unchanged input |
| Largest remainder and ties | Gno unit and filetest | 189 deterministic allocations and `51 50` VM output on a 101-credit equal budget |
| Host-first deployment | Signed protocol | Host at height 13, strategy files absent before independent deployment, host source identical afterward |
| Caller identity, registry owner and unregistered/unapproved submit | Signed protocol | Direct account registration and unapproved calls denied. Signed registered address matches the realm identity |
| Unauthorized approval, revocation and participant removal | Signed protocol | Direct wrong-account calls and admin-signed realm-mediated mutation abort |
| Host-specific approval and policy | Signed protocol | Rewards approval alone cannot submit to grants. Identical `50,50` allocations yield different decisions |
| Revocation, reapproval, metadata revision and re-registration | Signed protocol | Pending proposals reject, and a new registration needs fresh host approval |
| Wrong round and changed contributor and policy revisions | Signed protocol | Wrong round abort plus stale round and policy receipts |
| Ineligible, malformed recipient, duplicate, excessive limit and total | Gno unit and signed protocol | Reason code and exact round and balance readback |
| Contributor/snapshot input and output value copying | Gno unit and signed protocol | Editing input or returned copies did not change host participant state |
| Submitted and returned proposal arrays | Signed protocol | Strategy-side edits after submission and after readback leave stored amounts intact |
| Equal, weighted and milestone commits | Signed protocol | Per-round amounts and cumulative balances checked |
| Replay, competing or cancelled round | Signed protocol | No second credit write after successful commitment or round closure |
| Pending quota, approval and registry capacity, round recycling | Signed protocol | Bounds reject excess, cancellation, revocation, retirement and archive recover slots |
| Global proposal and receipt store | Gno unit | Twelve occupied records reject an additional submission, then accept the next ID after authorized cancellation and pruning |
| Actual post-write rollback | Isolated signed test | Aborted execution after first balance write, exact persistent pre/post equality |
| Consumer state isolation and Gnoweb | Signed protocol | Grants commits 80 while rewards remains at 150,150. Native HTML includes verified balances |

The runtime rollback assertion covers the injected post-balance-write location. Production-load capacity, operator rotation, additional fault points, and public Onyx state transitions require later checks.
