# Covenant

**Composable software. Constrained authority.**

Covenant is a Gno-native protocol for deploying allocation strategies independently of the hosts that use them. Strategies propose value-only transitions. A host authenticates the submitting realm, revalidates stored proposals against current state, and controls its own ledger. Rewards and grants track non-monetary demonstration credits.

[Phase 1 report](reports/phase1/PHASE_1_REPORT.md) · [Architecture](docs/ARCHITECTURE.md) · [Security model](docs/SECURITY_MODEL.md) · [Phase 0 report](reports/feasibility/PHASE_0_REPORT.md)

## Local verification

Use Linux, macOS, or WSL2 with Git and Python 3.12. Install checksum-verified `gno`, `gnokey`, and `gnodev` from **`v1.8.1-rc.1`**, and set `GNOROOT` to a checkout of commit `296f29ac3a70e2110bdc84c0975aa43625b31132`. The signed runner verifies the pin and creates disposable loopback nodes and keyrings using Gno’s public development fixture. [Pinned binaries and checksums](https://github.com/gnolang/gno/releases/tag/v1.8.1-rc.1)

```sh
git clone --depth 1 --branch v1.8.1-rc.1 https://github.com/gnolang/gno.git ../gno-phase1
export GNOROOT="$(cd ../gno-phase1 && pwd)"
mkdir -p .local

(cd chain && gno fmt -diff -imports=false ./... && gno lint -auto-gnomod=false ./... && gno test -v ./...)
python3 tests/integration/run_phase1.py protocol > .local/phase1-protocol.txt 2>&1
python3 tests/integration/run_phase1.py rollback > .local/phase1-rollback.txt 2>&1
python3 tests/integration/run_phase1.py baseline > .local/phase1-baseline.txt 2>&1
```

The baseline command extracts the Phase 0 Git checkpoint and runs the original regression without modifying its source, report, or transcript. The Phase 1 ABI uses new policy, contributor, round, proposal, and registry operations at the existing local package paths.

## Inspect a running chain

The signed runner prints the Gnoweb URL for a verified round. Host views accept `round/<id>`, `policy/<id>`, `proposal/<id>`, `approval/<path>`, or `balance/<address>`. The registry root lists invitations and active registrations. To query these views with the chain open, use `gnokey query -remote <RPC> -data '<host-path>:round/1' vm/qrender`. A pending proposal has no execution receipt. A rejection receipt records a completed transaction’s application decision.

The host overview lists stored approval records. The `approval/<path>` view reports whether the approval is effective against the current registry revision.

## Phase 2 verification

Use the same pinned toolchain and working directory as the local verification above. The workload uses a full 16-address balance table and defaults to 24 measured allocation cycles. The three fault runs deploy separate temporary copies of the host engine.

```sh
python3 tests/integration/run_phase2.py workload > .local/phase2-workload.txt 2>&1
python3 tests/integration/summarize_phase2.py .local/phase2-workload.txt
python3 tests/integration/run_phase2.py all-balances > .local/phase2-all-balances.txt 2>&1
python3 tests/integration/run_phase2.py round-marker > .local/phase2-round-marker.txt 2>&1
python3 tests/integration/run_phase2.py receipt > .local/phase2-receipt.txt 2>&1
```

[Phase 2 certification](reports/phase2/PHASE_2_REPORT.md) · [Onyx deployment prerequisites](docs/DEPLOYMENT.md)
