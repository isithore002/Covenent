# Covenant

**Composable software. Constrained authority.**

Covenant is a Gno-native framework for independently deployed extensions. An extension proposes a state transition. The host checks that proposal against its current policy and retains authority over what it commits. The Phase 0 example allocates non-monetary contributor reward credits.

See the [Phase 0 feasibility report](reports/feasibility/PHASE_0_REPORT.md), [architecture](docs/ARCHITECTURE.md), and [security model](docs/SECURITY_MODEL.md).

## Reproduce Phase 0

Use Linux, macOS, or WSL2 with Git, Python 3.10 or newer, and the official Gno binaries. The verified toolchain is **`v1.8.1-rc.1`**, source commit **`296f29ac3a70e2110bdc84c0975aa43625b31132`**. Download `gno`, `gnokey`, and `gnodev` for your platform from the release and verify them against its `CHECKSUMS.txt`. Place the binaries on `PATH`. [Pinned release and checksums](https://github.com/gnolang/gno/releases/tag/v1.8.1-rc.1)

```sh
git clone --depth 1 --branch v1.8.1-rc.1 https://github.com/gnolang/gno.git ../gno-phase0
export GNOROOT="$(cd ../gno-phase0 && pwd)"
gno version
gnokey version
gnodev local --help

(cd chain && gno lint -auto-gnomod=false ./... && gno test -v ./...)
(cd tests/feasibility/dynamic-registration && gno lint -auto-gnomod=false ./...)

mkdir -p .local
python3 tests/feasibility/run_phase0.py > .local/phase0-transcript.txt 2>&1
```

Run these commands from the Covenant repository root. The runner starts two temporary Gnodev chains, uses Gno’s public development key fixture in an isolated keyring, and binds RPC and Gnoweb to loopback. It prints the actual transaction hashes and exits with an error if an assertion fails. Each chain stops when its checks finish.

`chain/` contains the two pure packages, the protected rewards realm, and the equal and faulty strategies. `tests/feasibility/dynamic-registration/` contains the separate interface experiment. The production target for later authorized testing is Onyx (`onyx-1`). [Gno network configuration](https://docs.gno.land/resources/gnoland-networks/)
