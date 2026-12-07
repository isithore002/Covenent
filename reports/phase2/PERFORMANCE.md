# Phase 2 signed workload measurements

The workload ran under Ubuntu WSL2 on Linux `5.15.167.4-microsoft-standard-WSL2` with eight visible logical CPUs and Gno `v1.8.1-rc.1`. One serial client signed through `gnokey` against Gnodev on loopback. Client time includes signing, broadcast, and confirmation. Cycle wall time also includes state queries.

The complete suite recorded 177 signed transactions, consisting of 173 successful operations, one application rejection, and three expected aborts. The measured portion began with all 16 lifetime balance slots occupied. A roster of four existing addresses then used each round’s 101-credit budget across 24 create, propose, execute, and archive cycles. All 96 measured calls succeeded in 73.864 seconds. Independent accounting predicted and verified 2,824 cumulative credits including setup rounds. The final round and proposal sections were empty, and participant and policy limits were preserved.

| Operation | Samples | Gas min / median / max | Storage delta min / max | Client median / p95 / max |
| --- | ---: | --- | --- | --- |
| Create round | 24 | 4,822,255 / 4,822,300 / 4,822,405 | +28 / +28 B | 0.618 / 0.741 / 0.754 s |
| Propose | 24 | 19,509,416 / 19,509,471 / 19,510,695 | +453 / +464 B | 0.636 / 0.807 / 0.831 s |
| Execute proposal | 24 | 20,192,850 / 20,192,901 / 20,194,163 | +314 / +322 B | 0.606 / 0.831 / 1.007 s |
| Archive round | 24 | 14,790,184 / 14,790,225 / 14,791,514 | −795 / −772 B | 0.614 / 0.751 / 0.753 s |

Peak total gas for one cycle was 59,318,777. Chain-reported storage deltas summed to zero in 23 cycles and +42 bytes in cycle 21. That cycle reported +28, +464, +322 and −772 bytes in operation order. The observed retained tables remained within their fixed bounds. This run measures storage deltas for its specific workload and does not establish a zero-growth guarantee across all serialized state sizes. The figures are local samples, with nearest-rank p95, and do not estimate public-chain throughput or fees.

| Boundary check | Height | Transaction hash |
| --- | ---: | --- |
| Non-canonical contributor spelling rejected | 25 | `XAtwLKJOj181PVbw0mWh2q/PrcrCXahxZBjWeP8iAOM=` |
| Fifth policy rejected | 37 | `7DgA6ionwKvN6fRihDQ+6074Nx77aZLLImc4DK15RaE=` |
| Fifth concurrent participant rejected | 49 | `SzwsaLdQEKyzJq7s8REeBSQHH3rCxTsZWUQlJx4omWo=` |
| Seventeenth lifetime recipient rejected without a balance write | 139 | `3j9H+a2igHew9Ay7lH/Yisdx030r5JBkdMUm3KxRgts=` |

```sh
python3 tests/integration/run_phase2.py workload > .local/phase2-workload.txt 2>&1
python3 tests/integration/summarize_phase2.py .local/phase2-workload.txt
```

[96 transaction-level metrics and hashes](PERFORMANCE.tsv) · [Full signed workload log](../../.local/phase2-workload.txt)
