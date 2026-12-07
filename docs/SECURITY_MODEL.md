# Covenant security model

## Authority

The rewards and grants deployers are separate administrators. Only the immediate direct user call from the respective deployer can mutate that host’s administration or execute a proposal. The registry administrator controls invitations and retirement. Strategy registration crosses from the invited deployed path and matches the path-derived address. Registry owners can revise their own metadata and have no authority over consumer approvals. [Pinned interrealm specification](https://github.com/gnolang/gno/blob/296f29ac3a70e2110bdc84c0975aa43625b31132/docs/resources/gno-interrealm-v2.md)

Trusted code includes the two consumer wrappers, registry, pure host engine, types, and policy implementation. Treat the submission payload as untrusted even if its source is an approved strategy. The protected commit path invokes no strategy code and accepts no external interface or function value. Phase 0’s interface finding remains NO-GO for callback-based commitment.

## Isolation and receipts

The host keeps its state handle private. Snapshots, proposal payloads, receipts, and registration lookups carry value fields and fixed-size arrays. A validator receives trusted current state from the host. A successful transaction may carry a rejected application receipt. An aborted transaction yields a chain error and can consume fees. Its application state and receipt writes roll back together.

Contributor and allocation recipient validation requires the canonical lowercase Gno address spelling before identity comparisons. The native approval detail view reports effective approval only while the current registry record is active and matches the host’s stored registration reference.

## Limits

The checked bounds are eight registry records, four participants, four policies, four live round records, four approvals, twelve retained proposals and receipts, two pending proposals for each strategy and round, sixteen lifetime credited addresses per host, and bounded paths, metadata, amounts, and revisions. Recovery is administrative. An approved strategy can cause temporary proposal pressure before an operator cancels, prunes or archives. Policy slots and lifetime credited-address slots are retained, and a new allocation requiring a seventeenth account fails without partial ledger effects. Archival requires a finalized round and preserves the monotonically increasing high-water mark and cumulative balances.

Administrative key loss, governance and rotation, public fee limits, and production capacity planning remain separate review items. [Threat model](THREAT_MODEL.md) · [Phase 1 security evidence](../reports/phase1/SECURITY_EVIDENCE.md) · [Phase 2 certification](../reports/phase2/PHASE_2_REPORT.md)
