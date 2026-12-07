# Actual mid-write rollback

The runner copied the Gno workspace into a temporary directory and patched the unique balance assignment in the shared host engine. Immediately after the first write it read back the new balance of 50 and raised `TEST_MID_WRITE_AFTER_BALANCE_50`. The runner deployed this copy to a separate loopback chain. The production source and unsigned Onyx bundle have no fault-injection entry point.

```sh
python3 tests/integration/run_phase1.py rollback > .local/phase1-rollback.txt 2>&1
```

The round budget was 100 and the independently deployed equal strategy’s proposal 1 requested 50 for each eligible contributor. At height 33 the signed `ExecuteProposal(1, 1)` aborted with the exact injected reason. The transaction consumed 18,474,236 gas and printed hash `bPMhEbVAHxFNrc/U11bXyr0v1OvOrlTt088sN8pCL04=`.

| Persistent query | Before execution | After the abort |
| --- | --- | --- |
| Round 1 | `OPEN`, revision 1, budget 100, remaining 100, committed proposal 0 | Exact match |
| Administrator balance | `0` | `0` |
| Developer balance | `0` | `0` |
| Proposal 1 and receipt view | `PENDING`, empty reason and operator, committed 0, execution revision 0 | Exact match |

Each observation came from a fresh query after the transaction. The failure was injected after a real protected write with no manual balance reset. The run demonstrates rollback for the pinned VM at that write location. [Full signed rollback transcript](../../.local/phase1-rollback.txt) · [Transaction index](TRANSACTIONS.tsv)
