# Covenant Phase 0 feasibility report

**Decision on 5 December 2026 (IST)**

**GO for the two-phase protocol core.** A protected host deployed before either strategy. Two strategy realms later deployed under a different signer and namespace. The host authenticated and accepted their proposals without being redeployed. A proposal of `40 + 61` credits on a budget of `100` was rejected with the ledger at `0,0`. A proposal of `50 + 50` committed, and the ledger stayed at `50,50` after a replay and a competing proposal.

**NO-GO for callbacks in the protected commit path.** The isolated interface experiment successfully persisted a benign implementation and called it in a later transaction. The callback and its host both reported the host’s identity. This observation concerns realm identity. Active storage authority during the callback requires separate evidence.

## Environment and network compatibility

- The workspace was empty, so it was initialized as a Git repository on branch `main`. The Windows host was build `26300`. Its registered Ubuntu 24.04 WSL2 instance failed to start because `H:\wsl\ext4.vhdx` was missing. A checksum-verified Ubuntu 24.04.5 image was imported as a separate `CovenantPhase0` WSL2 instance. It reported Linux `5.15.167.4-microsoft-standard-WSL2`.
- The pinned source checkout resolved to commit `296f29ac3a70e2110bdc84c0975aa43625b31132`. The official Linux amd64 `gno` and `gnokey` both reported `v1.8.1-rc.1`. The matching `gnodev` executable printed `local --help` and hosted both chains. SHA-256 values for the three executables matched the release’s `CHECKSUMS.txt`. The Gno modules declare language version `0.9`. [Pinned Gno release](https://github.com/gnolang/gno/releases/tag/v1.8.1-rc.1)
- Public read-only checks confirmed that `https://rpc.onyx.testnets.gno.land:443/status` returned chain ID `onyx-1` at height `1,643,827`. Its `node_info.version` reported the consensus protocol version. The Onyx web status returned `gnoland.version` `v1.8.1-rc.1` at height `1,643,831`, and the official upgrade ledger names the same release and commit. This pins the local VM to the release identified on Onyx. The signed deployment and execution evidence below is for local `dev`. [Onyx web status](https://onyx.testnets.gno.land/status.json) · [Official Onyx upgrade ledger](https://github.com/gnolang/gno/blob/master/misc/deployments/onyx.gno.land/UPGRADES.md) · [Gno network reference](https://docs.gno.land/resources/gnoland-networks/)

## Implementation and package identities

| Role | Canonical path |
| --- | --- |
| Shared types | `gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/types` |
| Pure validation | `gno.land/p/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/policy` |
| Protected rewards host | `gno.land/r/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/rewards` |
| Equal strategy | `gno.land/r/g1kcdd3n0d472g2p5l8svyg9t0wq6h5857nq992f/covenant/strategies/equal` |
| Faulty strategy | `gno.land/r/g1kcdd3n0d472g2p5l8svyg9t0wq6h5857nq992f/covenant/strategies/faulty` |
| Isolated interface host | `gno.land/r/g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5/covenant/interface_host` |
| Isolated interface provider | `gno.land/r/g1kcdd3n0d472g2p5l8svyg9t0wq6h5857nq992f/covenant/interface_provider` |

The administrator and developer signer addresses are the two namespaces above. They come from indices `0` and `1` of the pinned upstream Gno development fixture. The runner imported the addresses into a temporary keyring and signed only against loopback. The rewards-host registration view recorded the equal strategy’s immediate caller address as `g10l7le72ex4ad3wewtl8gn8jrgzah72pa9ynlq2`, distinct from the developer transaction signer.

The host uses `cur.Previous()` for immediate caller authentication. An EOA calling `Register` directly got `AUTH_STRATEGY_REALM`. The developer’s call through the deployed equal realm succeeded. An administrator-signed call through the faulty realm got `AUTH_ADMIN` at the target because the immediate caller was the faulty realm. A strategy’s signed transaction could edit the eligibility array in its local snapshot copy and return the changed address. The exact host round view stayed intact. See the pinned [interrealm specification](https://github.com/gnolang/gno/blob/296f29ac3a70e2110bdc84c0975aa43625b31132/docs/resources/gno-interrealm-v2.md).

The host exposes on-chain `Render` views for rounds, strategies, and proposals. It imports the two pure packages and standard libraries. `qfile` verified that both strategy files were absent when the host was already deployed and that the host’s `rewards.gno` source was identical after the checks. The runner fetched the final round through native Gnoweb and verified the HTML contained `ledger=50,50`.

## Commands and observed checks

The successful run used these commands. Paths below are relative to the Covenant root except for the pinned Gno checkout and tool binaries. The full transcripts include each `gnokey add`, `gnokey maketx addpkg`, `gnokey maketx call`, and `gnokey query` invocation along with its output. See the [signed feasibility runner](../../tests/feasibility/run_phase0.py) and the [captured transcript](../../.local/phase0-transcript.txt).

```sh
export PATH=/opt/covenant/bin:/usr/bin:/bin
export GNOROOT=/opt/covenant/gno-src
git -C /opt/covenant/gno-src rev-parse HEAD
gno version
gnokey version
gnodev local --help

(cd chain && gno fmt -diff -imports=false ./... && gno lint -auto-gnomod=false ./... && gno test -v ./...)
(cd tests/feasibility/dynamic-registration && gno fmt -diff -imports=false ./... && gno lint -auto-gnomod=false ./... && gno test -v ./...)
python3 tests/feasibility/run_phase0.py > .local/phase0-transcript.txt 2>&1
```

The runner started Gnodev from empty temporary directories with `-no-examples`, `-no-watch`, an empty `-extra-root`, and `-unsafe-api=false`. On the rewards chain, RPC bound to `127.0.0.1:52157` and Gnoweb to `127.0.0.1:54923`. The interface experiment used a second fresh chain with RPC at `127.0.0.1:51641`. Both were `dev` and stopped when the checks finished. The signed calls used `-simulate skip`, so expected errors reached the local chain and produced transaction hashes. The localhost ports identify the recorded session.

Formatting and lint passed in both workspaces. The Gno policy package passed `TestValidateValid` and `TestValidateRejects`. The two functions covered two accepted inputs and fourteen rejected inputs, including stale fields, duplicate or ineligible recipients, recipient share, and signed integer extremes. The remaining packages were checked by lint and by the VM during `addpkg`. All five prototype packages and both interface experiment packages deployed successfully. The signed runner completed both suites with exit code `0`.

### Protected state and receipts

The following fields were taken from the complete `round/1` render output. The runner compared the full render text, including the two eligible addresses, before and after each rejected execution.

| Observation | Open | Round revision | Policy version | Budget | Remaining | Share limit | Ledger |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Before and after denied direct calls and the snapshot edit | Yes | 1 | 1 | 100 | 100 | 6,000 BPS | `0,0` |
| Before and after stale-policy, over-budget, revoked-strategy, and stale-registration rejections | Yes | 2 | 2 | 100 | 100 | 6,500 BPS | `0,0` |
| After the valid execution | No | 3 | 2 | 100 | 0 | 6,500 BPS | `50,50` |
| After replay, competing execution, and post-close submission | No | 3 | 2 | 100 | 0 | 6,500 BPS | `50,50` |

- **Invalid proposal 2.** The first contributor’s `40` credits passed the check for an individual entry. The second entry requested `61` where `60` remained. The execution transaction succeeded at the chain level and recorded `status=REJECTED reason=BUDGET_EXCEEDED committed=0 execution_revision=0`. Both ledger entries stayed at zero.
- **Valid proposal 5.** The stored and committed payloads both held `50` credits per contributor. The execution recorded `status=COMMITTED reason=OK committed=100 execution_revision=3`. The replay aborted with `PROPOSAL_FINALIZED`. The pending proposal 6 received a `ROUND_CLOSED` rejection. Proposal 5’s receipt was identical before and after those attempts.
- **Other changes.** A policy change advanced both round and policy revisions, so proposal 1 was rejected. Revocation blocked proposal 3. Reapproval did not reauthorize proposal 4 because its captured strategy registration revision was stale. The unauthorized attempt to execute proposal 1 left it pending until the authorized operator executed it.

### Confirmed transactions on the rewards chain

Hashes are recorded as printed by `gnokey` in base64. `Aborted` means the chain executed the transaction with an application error. A rejection code without `Aborted` means the transaction succeeded and persisted a rejection receipt.

| Height | Operation | Result | Gas used | Transaction hash |
| ---: | --- | --- | ---: | --- |
| 3 | Deploy types | OK | 2,995,941 | `h7L/J3etOtWsX/sZfeVjLDDal5dMg6+Mzo+EGmhfGMA=` |
| 5 | Deploy policy | OK | 9,620,417 | `eCGmOC1Wh9pYkQm8oepZpTCYPgVfK1Ir1B9wKDpzepk=` |
| 7 | Deploy rewards | OK | 24,654,915 | `mqXeaL7H/8GM5WkNotl3kSc4bOdKXJAc84dMm5mq8Rw=` |
| 9 | Open round 1 | OK | 11,410,368 | `8Ga+w6VRKByLxXoBB/nklf1ThlnDht61tNhsJNpawFw=` |
| 11 | Deploy equal strategy | OK | 5,290,643 | `ahzU03+Tu+gjksArMnwD2hdVID4jticeCNqM6mVKKmY=` |
| 13 | Deploy faulty strategy | OK | 5,360,023 | `TDV4lYKmkb8OXX/rdrz/UY0DRjxtJT75/8+Jp+XgoAI=` |
| 15 | Developer calls host registration directly | Aborted `AUTH_STRATEGY_REALM` | 1,594,905 | `r6+pJUw6F/vFoddvZaCn3t1pR/dKstwFaQQiCnrVKfk=` |
| 17 | Equal realm registers | OK | 3,976,305 | `YaFYaOt15+4/o/DxIycyV6GbVP+WrxtJailiaHlCzew=` |
| 19 | Equal realm submits before approval | Aborted `UNAPPROVED_STRATEGY` | 3,502,355 | `630nfsqdyXvOZOjZU0/ISzC+8Jd37IIkctrdzupi4D8=` |
| 21 | Faulty realm registers | OK | 4,058,040 | `S52KwMRJuJlZ4R/9wRfOaimrYFR+SBf5pau68eY3hJs=` |
| 23 | Developer tries to approve equal | Aborted `AUTH_ADMIN` | 1,660,746 | `nMkkC4HQdkZp65AoOCtQR+6xlM7nbArqZcf6dIcI0O8=` |
| 25 | Administrator approves equal | OK | 3,037,985 | `3CuTWTgxBaKC/L+SiUDi9jJRUF82DzFzdh6HeqR0b4k=` |
| 27 | Administrator approves faulty | OK | 3,108,970 | `w5xY08RX/ZBNF28eXfei7WPNjo1GuI0kXjBFm0hXPe8=` |
| 29 | Developer tries to change the share limit | Aborted `AUTH_ADMIN` | 1,659,946 | `GK1GY+VMXG+exuSR3HuuOJrKSmUXnGQ24afPHcn2ad8=` |
| 31 | Administrator calls share-change fixture through the faulty realm | Aborted `AUTH_ADMIN` | 1,957,449 | `4X56/u+jP4OIEWhwJ3CPEItgaib1HrJGGrVY1jfc6hs=` |
| 33 | Faulty realm edits its snapshot copy | OK | 2,371,342 | `RdED+puR618TmgArg4FZ5g1HlAbGT2LY92dp0sPiaJI=` |
| 35 | Equal submits proposal 1 | OK | 5,381,147 | `6BUew8taHqJDeHjX+vqhUpS3VRGxHZejPIuzGPHqedQ=` |
| 37 | Developer tries to execute proposal 1 | Aborted `AUTH_ADMIN` | 1,660,666 | `IpyajNyNTb7ppxVovDWUmVvyIVF0RKgMvZHi0x1bD+Y=` |
| 39 | Administrator updates the share limit | OK | 3,458,089 | `dyIPqqW1vBJjWLgReYjbfVvlS/GN1S4djSDAeRjkyS8=` |
| 41 | Execute proposal 1 | `STALE_POLICY` | 4,515,196 | `yA1dDSfgnZn5atTiMW8PMEzMIgTzsLrJYLNOBWOzEkU=` |
| 43 | Faulty submits proposal 2 | OK | 5,459,063 | `KgCuKt3xlVQbe5Vrj/DeRjmbOww2Agb5W5Ld8TaUwWg=` |
| 45 | Execute proposal 2 | `BUDGET_EXCEEDED` | 4,544,691 | `VHL5M+lNJGDEqWdXIiMPwQrxGF+Urhd/pG7TVFaSWo8=` |
| 47 | Equal submits proposal 3 | OK | 5,381,507 | `xj3ztjjqN5gs3+F4o+UAOejUm0XeP/APCxXizJmROxE=` |
| 49 | Equal submits proposal 4 | OK | 5,381,507 | `TsTVVRk2X38llmyBHtCrl5abCidbAt1cZIi0i0IgTA8=` |
| 51 | Administrator revokes equal | OK | 2,703,020 | `a2akiKcHCuq5ngnPzNn9LR684S6DrOWtriiKFfD00Eo=` |
| 53 | Execute proposal 3 | `STRATEGY_REVOKED` | 3,721,201 | `27gEnRTGnr1GX/TUbknF2Zan92lsTW8WtSkli0hqIwU=` |
| 55 | Administrator reapproves equal | OK | 2,703,010 | `Ve3O27FMro92b8+/EC4nm8Mg8VNmlxRBe1eqT5YOu2U=` |
| 57 | Execute proposal 4 | `STALE_REGISTRATION` | 3,722,250 | `2wewHWaug8ZNzVa8QE0arO4LdYGO2ugddWTzK8gNiqg=` |
| 59 | Equal submits proposal 5 | OK | 5,381,507 | `nOqhlxiwCpC2qFg/KMdOZ7ya/3VTTg1Unsz7Vs6i9j0=` |
| 61 | Equal submits proposal 6 | OK | 5,381,507 | `C5G3xr1h7YndYIKw8n6RdZp12wtOmYXTuFIjN/HVh8M=` |
| 63 | Execute proposal 5 | Committed 100 | 4,627,685 | `s3IDdqoyOT6y+IiQ1WOTnHNgK4FaFiRAmCPb5I/zy9g=` |
| 65 | Replay proposal 5 | Aborted `PROPOSAL_FINALIZED` | 2,294,123 | `0jQE2ZLfD3EQJSfuNrip9dSijv4/vROcCi0jw2Ff92A=` |
| 67 | Execute proposal 6 | `ROUND_CLOSED` | 3,502,442 | `9X49/vZew3Ayz2Ly7h4wU6bYIN39r6Y69jAv8pu/VAc=` |
| 69 | Submit after closure | Aborted `ROUND_CLOSED` | 3,508,854 | `FmJ6L8RvZZCQVLQuaic4oTY3o/qsXLqYz48VImA0fGE=` |

The local host deployment increased occupied storage by `154,597` bytes and the receipt reported a storage deposit of `15,459,700ugnot`. The over-budget rejection grew receipt storage by `46` bytes and the valid execution by `34` bytes. These are local observations for the pinned build and this fixture.

### Isolated interface experiment

The experiment host declared a `Quoter` interface and persisted a benign provider registered from an independently deployed realm. A subsequent transaction invoked `ReadQuote`. It returned `7`, then reported the `interface_host` path twice, once from `unsafe.CurrentRealm()` inside the provider method and once from `cur.PkgPath()` in the host. The initial harness assumed the first path would name the provider. That assertion failed. The pinned specification documents that non-crossing calls can borrow storage context without switching realm identity. Consequently this successful scalar dispatch gives no evidence that arbitrary callbacks are safe over protected state. The two-phase architecture has no such dependency. [Pinned specification on the two contexts](https://github.com/gnolang/gno/blob/296f29ac3a70e2110bdc84c0975aa43625b31132/docs/resources/gno-interrealm-v2.md#2-realm-context-and-realm-storage-context)

| Height | Operation | Gas used | Transaction hash |
| ---: | --- | ---: | --- |
| 3 | Deploy interface host | 3,546,616 | `P2ZaNUrGWIjMw/WxKfzEcTy5OTl5rSI2iTVpf6Z3eLU=` |
| 5 | Deploy interface provider | 3,586,441 | `0+5IXjb1vgHzF8WQPQTzuiCJs8Mg6WPDv6tgphFH36c=` |
| 7 | Register and persist provider | 2,720,496 | `e3KRmJa+b/p+AGniQjvQOBizn1PCTbFnRgjVT5r9yFU=` |
| 9 | Read quote through interface | 1,685,078 | `jQC6R2swpb5if5h4dQBHmuUecdd7T4PH8WcEGL1VP6s=` |

## Failed attempts and remaining risks

- The existing WSL instance had a missing disk. An initial native build command also treated `gnodev` as part of the root Go module. It is a nested module and the corrected native build completed. The signed experiment used the checksum-verified Linux release binaries. An initial local RPC readiness attempt on the Windows-mounted source tree exceeded the polling window. The final reproduction used the same pinned source on the WSL filesystem and a 90-second readiness limit.
- Gno lint caught a `fmt` import absent from the pinned stdlib and the attempt to name a local variable `cap`. The final source uses `strconv` for rendering and `maxShare` in the strategy. The absent-file assertion was also corrected to match `vm/qfile`’s `is not available` response.
- The initial `10,000,000` gas ceiling blocked two host deployment attempts. The first used `10,003,568` gas (`qdiDXNlYf4M7OcQK7ALnp3jG4vtT6OP6sJHxUOOXAOg=`) and the second used `10,475,248` (`646dVEp4OjXZdVVN1LoaehIu+W4XIyE77P770w4puQQ=`). The final runner used a `100,000,000` local ceiling. Earlier runs and all hashes are in the captured `.local/phase0-attempt-*.txt` transcripts.
- While the model bounds allocations, registration, and proposal storage, the prototype covers two contributors and lacks quota management. A newly registered realm can consume a vacant registry slot, and an approved realm can consume a round’s proposal slots. Capacity saturation, recovery, and tighter storage planning remain open. The host stores per-round credits and has fixed eligibility and budget once a round opens.
- The run exercised exact state comparisons for validated rejections and for aborted calls at the authorization and replay guards. A failure injected after a ledger write, arbitrary callback storage authority, public-chain deployment conditions, and the Phase 2 adversarial matrix remain unverified. See the [invariants matrix](../../docs/INVARIANTS.md).

Phase 1 is the recommended next implementation phase after review of this evidence. Retain the host-controlled commit boundary, extract the reusable registry and validation APIs, and address capacity and storage costs as the model grows.
