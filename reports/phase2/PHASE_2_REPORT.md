# Covenant Phase 2 internal certification

**GO for the exercised local protocol scope.** Gno remained pinned to `v1.8.1-rc.1`. Phase 2 corrected address canonicalization and the effective-approval view, reran the Phase 1 protocol and rollback regressions, and extended coverage for full tables, additional fault points, and sustained signed execution.

The two-phase commit path, realm identity guards, copied value boundary, separate consumer state, monotonic IDs, and callback exclusion were retained. All new signed checks ran on disposable loopback chains using public development fixtures. This is internal certification of the tested paths.

[Pre-change baseline](BASELINE.md) · [Review findings](FINDINGS.md) · [Performance evidence](PERFORMANCE.md)

## Findings and checks

| Review item | Observed result |
| --- | --- |
| Address identity | The pre-fix Gno test reproduced acceptance of an uppercase spelling. The fixed validator and signed contributor admission rejected it. |
| Approval visibility | Both native hosts tracked current registration revisions in the approval detail. Retirement disabled both views. Fresh approval restored the consenting host’s view only. |
| Participant and policy tables | A fifth entry in each four-slot table was rejected. Participant replacement and policy update worked within the bounds. |
| Lifetime ledger capacity | After 16 addresses had credits, an allocation requiring a 17th was rejected. Fresh queries preserved all balances and the round. A replacement roster of existing addresses then committed successfully. |
| Allocation bounds | One new generated Gno test checked 768 combinations against a separate capacity oracle for the three SDK modes. The filetest still printed `51 50`. |
| Sustained workload | 24 cycles at a full balance table completed 96 measured transactions. The final ledger matched the accounting oracle, the 17th address stayed at zero, and reused slots left no round or proposal records behind. |

The Phase 0 and Phase 1 reports and original transaction index retain their original contents. The earlier protocol baseline replay passed 149 transactions. The Phase 1 regression after the fixes also passed 149, including the signed rejection and replay cases. The old first-write rollback check passed against the revised code.

## Rollback after additional writes

Each fault was inserted into a temporary copy of the shared engine and deployed to its own loopback chain. The abort conditions checked the staged write at the fault location. All runs queried the persisted round, both balances, and the proposal and receipt output before and after execution.

| Injected failure | Height | Gas used | Observed result |
| --- | ---: | ---: | --- |
| After both balances became 50 | 33 | 18,545,806 | Aborted with `TEST_AFTER_ALL_BALANCE_WRITES` |
| After the round was marked committed | 33 | 18,530,208 | Aborted with `TEST_AFTER_ROUND_MARKER` |
| After the successful receipt was assigned | 33 | 18,538,292 | Aborted with `TEST_AFTER_RECEIPT_WRITE` |

Every post-abort read matched the pre-execution state. Both balances were `0`, the round remained open with `100` remaining and commitment marker `0`, and the proposal remained pending without a receipt. The separately initialized chains produced the same signed execute hash, `bPMhEbVAHxFNrc/U11bXyr0v1OvOrlTt088sN8pCL04=`, with a different fault and gas result on each chain. [Both balances](../../.local/phase2-all-balances.txt) · [Round marker](../../.local/phase2-round-marker.txt) · [Receipt](../../.local/phase2-receipt.txt)

## Final test results

| Category | Passed | Failed |
| --- | ---: | ---: |
| Current Gno unit functions | 9 | 0 |
| Current Gno VM filetest | 1 | 0 |
| Phase 1 signed protocol groups after the fixes | 24 | 0 |
| Phase 1 signed first-write rollback groups after the fixes | 2 | 0 |
| New signed capacity, review, and workload groups | 7 | 0 |
| New isolated rollback runs | 3 | 0 |

Formatting, lint, and unsigned Onyx bundle lint passed. The initial address test failure established the defect. The first workload reached the end of its signed calls but an assertion incorrectly required exact blank-line spacing in the native view. The rerun checked the contents of the round and proposal sections. Transaction-level rejections and aborts expected by the tests are distinct from test failures.

## Reproduce

With the pinned Gno installation in the [README](../../README.md), run the following commands from the repository root.

```sh
(cd chain && gno fmt -diff -imports=false ./... && gno lint -auto-gnomod=false ./... && gno test -v ./...)
python3 tests/integration/run_phase1.py protocol > .local/phase2-post-protocol.txt 2>&1
python3 tests/integration/run_phase1.py rollback > .local/phase2-post-rollback.txt 2>&1
python3 tests/integration/run_phase2.py workload > .local/phase2-workload.txt 2>&1
python3 tests/integration/run_phase2.py all-balances > .local/phase2-all-balances.txt 2>&1
python3 tests/integration/run_phase2.py round-marker > .local/phase2-round-marker.txt 2>&1
python3 tests/integration/run_phase2.py receipt > .local/phase2-receipt.txt 2>&1
python3 tests/integration/summarize_phase2.py .local/phase2-workload.txt
```

[Post-change Gno tests](../../.local/phase2-post-unit.txt) · [Post-change protocol](../../.local/phase2-post-protocol.txt) · [Post-change first-write rollback](../../.local/phase2-post-rollback.txt) · [Full workload transcript](../../.local/phase2-workload.txt)

## Release boundary

Onyx authorization, real namespace ownership, account funding, public fee and storage estimation, and signed deployment remain separate gates. The bounded design currently admits four policies and sixteen lifetime credited addresses per host. The timed workload exercised one serial loopback client. Concurrent public traffic, operator rotation, and VM fault points beyond the exercised paths remain unverified.
