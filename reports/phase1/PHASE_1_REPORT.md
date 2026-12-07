# Covenant Phase 1 protocol core

**GO for Phase 1 on 5 December 2026 (IST).** The two-phase protocol passed the local acceptance gates on pinned Gno `v1.8.1-rc.1`. Rewards accepted equal, weighted and milestone proposals from independently deployed strategy realms. Grants exercised the same shared engine under a separate administrator, eligibility set, approval list, policy, and ledger. Public Onyx certification is pending.

## Checkpoint and environment

The original Phase 0 code was checkpointed at `df00a089b54caa089a855a098f363508b2df1048`. The original formatting, lint, Gno tests and signed regressions passed before the changes. A second pass replayed the archived checkpoint after implementation, with two Gno test functions and 38 signed transactions. The original Phase 0 report, runner, and captured transaction evidence were preserved.

Runs used the existing Ubuntu 24.04.5 WSL2 instance, Python 3.12.3, the pinned Gno release binaries, and Gno root commit `296f29ac3a70e2110bdc84c0975aa43625b31132`. The protocol and rollback chains used loopback RPC and development keys. The live read-only Onyx status check returned `onyx-1` and the same release at height 1,644,336. [Onyx status](https://onyx.testnets.gno.land/status.json)

## Implementation

- Expanded `types` and `policy`, added the pure allocation `sdk` and shared host state package. Validation enforces absolute and basis-point caps, bounded math, eligible recipients, exact proposal freshness, and explicit partial or full-budget policy.
- Added a global, invitation-bounded registry with authenticated realm registrations and owner-controlled metadata revisions. Rewards and grants each approve strategy registrations and own independent state. Reapproval and re-registration invalidated queued proposals.
- Evolved rewards at its existing package path and added grants, weighted and milestone realms. Equal and faulty retain their Phase 0 canonical paths. The Phase 1 ABI requires a fresh deployment and adds explicit participant, policy and lifecycle operations. No production package includes the signed copy probe or the generated rollback fault.
- Added native round, proposal, policy, approval, and balance views, a local signed runner, a source-only Onyx bundle script, and the [deployment prerequisites](../../docs/DEPLOYMENT.md).
- Updated README and AGENTS, added the threat model, test plan and prior art, and updated the project, architecture, security and invariant documentation. The earlier architectural decisions remain the foundation of the two-phase execution boundary.

## Commands and counts

These commands ran in WSL from the repository root with `PATH=/opt/covenant/bin:/usr/bin:/bin` and `GNOROOT=/opt/covenant/gno-src`. The signed transcripts contain the exact `gnokey` operations, stdout, errors, and hashes. Gno’s `addpkg --help` emitted the deployment flags and exited with its usage status.

```sh
(cd chain && gno fmt -diff -imports=false ./... && gno lint -auto-gnomod=false ./... && gno test -v ./...)
python3 tests/integration/run_phase1.py protocol > .local/phase1-protocol.txt 2>&1
python3 tests/integration/run_phase1.py rollback > .local/phase1-rollback.txt 2>&1
python3 tests/integration/run_phase1.py baseline > .local/phase1-baseline.txt 2>&1
python3 scripts/prepare_onyx.py --admin g10l7le72ex4ad3wewtl8gn8jrgzah72pa9ynlq2 --developer g1qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqluuxe --output .local/onyx-dry-source
(cd .local/onyx-dry-source && gno lint -auto-gnomod=false ./...)
gnokey maketx addpkg --help
```

The unsigned bundle used two public placeholder addresses solely to verify path rewriting and compilation. Those addresses were never used as signers.

| Category | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| Gno unit test functions | 7 | 0 | 0 |
| Gno VM filetests | 1 | 0 | 0 |
| Named signed protocol check groups | 24 | 0 | 0 |
| Named signed rollback check groups | 2 | 0 | 0 |
| Archived Phase 0 replay suite | 1 | 0 | 0 |

The generated allocation test covered 189 budget, cap and strategy combinations inside one Gno unit test. The policy rejection unit test covered 20 inputs inside one function. The filetest printed the expected `51 50` tie-break result. An earlier filetest run failed on the fixture package name and passed after that name was aligned with its declared path.

| Signed run | Total transactions | Successful without rejection | Application rejection receipts | Chain-level aborts |
| --- | ---: | ---: | ---: | ---: |
| Phase 1 protocol | 149 | 108 | 18 | 23 |
| Phase 1 rollback | 16 | 15 | 0 | 1 |
| Phase 0 checkpoint replay | 38 | 25 | 5 | 8 |

The rejection receipts and aborts above were expected outcomes exercised by passing checks. The [transaction index](TRANSACTIONS.tsv) contains all 203 entries from these runs. The full local logs are [protocol](../../.local/phase1-protocol.txt), [rollback](../../.local/phase1-rollback.txt), and [checkpoint replay](../../.local/phase1-baseline.txt).

## Observed ledger results

| Operation | Application result | Reward balances | Grant balances |
| --- | --- | --- | --- |
| Rewards proposal `40 + 61`, budget `100` | `ERR_BUDGET_EXCEEDED` | `0,0` | `0,0` |
| Grants proposal `50 + 50`, max share 4,000 BPS | `ERR_RECIPIENT_LIMIT` | `0,0` | `0,0` |
| Rewards equal proposal `50 + 50` | Committed `100` | `50,50` | `0,0` |
| Rewards replay and competing execution | Abort and `ERR_ROUND_CLOSED` receipt | `50,50` | `0,0` |
| Weighted `25 + 75`, then milestone `75 + 25` | Both committed | `150,150` | `0,0` |
| Grants partial `40 + 40` | Committed `80` with `20` remaining | `150,150` | `40,40` |

Capacity tests reclaimed round, proposal and registry slots and verified non-reused IDs. The rollback test triggered a real abort after writing the first balance. Fresh queries showed both balances at zero, the round open and uncommitted, and proposal 1 still pending without a receipt. See [capacity evidence](CAPACITY_EVIDENCE.md), [rollback evidence](ROLLBACK_EVIDENCE.md), [security evidence](SECURITY_EVIDENCE.md), and [the test matrix](TEST_MATRIX.md).

## Open gates and next phase

The production scope remains bounded to four policies and sixteen lifetime credited addresses per host. Public account funding, signer permissions, exact package availability and simulation are still unverified. Arbitrary callback storage authority, operator key rotation, capacity under production workload, and the broader Phase 2 adversarial matrix remain outside this GO decision.

**Recommended next phase:** Phase 2 adversarial and operational testing, with special attention to namespace and registration churn, lifetime limits, gas and storage costs, and more failure points in the commit path. Onyx signing and certification remain a separate authorized gate.
