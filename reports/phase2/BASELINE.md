# Phase 2 baseline

The complete existing regression suite passed before the first Phase 2 source edit. The working tree already contained the Phase 1 implementation. Git HEAD was the Phase 0 checkpoint `df00a089b54caa089a855a098f363508b2df1048`.

| Check | Result |
| --- | --- |
| Recorded Phase 1 transaction index compared with the original transcripts | All 203 hashes matched in order across 149 protocol, 16 rollback, and 38 archived Phase 0 transactions |
| Original Phase 0 transcript compared with its report | All 38 hashes matched |
| Current-worktree formatting, lint, and Gno tests | Passed, with 7 unit functions and 1 VM filetest |
| Current-worktree signed protocol replay | 24 check groups passed across 149 signed transactions |
| Existing first-balance-write rollback replay | 2 check groups passed across 16 signed transactions |
| Archived Phase 0 replay | Passed across 38 signed transactions |
| Unsigned Onyx source staging and lint | Passed with two non-signing placeholder addresses |

The source and transcripts corroborated host-first deployment, independent consumer and registry state, copied snapshots and proposals, stale and replay rejection, capacity recovery, native Gnoweb output, and actual rollback after a balance write. The loopback runs used the existing Ubuntu WSL2 instance and Gno `v1.8.1-rc.1` at `296f29ac3a70e2110bdc84c0975aa43625b31132`.

```sh
export PATH=/opt/covenant/bin:/usr/bin:/bin
export GNOROOT=/opt/covenant/gno-src
mkdir -p .local
(cd chain && gno fmt -diff -imports=false ./... && gno lint -auto-gnomod=false ./... && gno test -v ./...) > .local/phase2-pre-unit.txt 2>&1
python3 tests/integration/run_phase1.py protocol > .local/phase2-pre-protocol.txt 2>&1
python3 tests/integration/run_phase1.py rollback > .local/phase2-pre-rollback.txt 2>&1
python3 tests/integration/run_phase1.py baseline > .local/phase2-pre-baseline.txt 2>&1
```

[Unit transcript](../../.local/phase2-pre-unit.txt) · [Protocol transcript](../../.local/phase2-pre-protocol.txt) · [Rollback transcript](../../.local/phase2-pre-rollback.txt) · [Phase 0 replay transcript](../../.local/phase2-pre-baseline.txt) · [Original Phase 1 index](../phase1/TRANSACTIONS.tsv)
