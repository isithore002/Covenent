# Threat model

| Actor or condition | Concern | Control |
| --- | --- | --- |
| External account or realm | Claiming an approved strategy or inheriting an administrator signature through another realm | VM immediate caller check, exact path and address, direct EOA administrator check |
| Registered realm | Claiming authority in a second host | Each host owns its approval and revision |
| Approved strategy | Excessive, duplicate, malformed, or stale allocation | Host revalidates the stored transition and compares every freshness field |
| Approved strategy | Temporary storage pressure | Per-strategy round quota, total storage bounds, administrator lifecycle recovery |
| Receipt pruning or replay | Reuse of a former proposal or round ID | One-way state transitions, high-water marks, and monotonic ID allocation |
| Data crossing realm boundaries | Aliased reference to host state | Fixed arrays and scalar values, private state handles |
| VM failure after a write | Partial ledger commit | Transaction rollback verified with a local-only instrumented copy |
| Compromised administrator | Incorrect recipients, policies, approvals, or censorship | Trust boundary. Multisig, role separation, and rotation require subsequent design |
| External interface dispatch | Unverified storage authority | Host commitment has no strategy callback mechanism |

Public deployment still needs validation of account permissions, chain resource limits, fee estimates, and operational key handling. [Executed evidence and open limits](../reports/phase1/SECURITY_EVIDENCE.md)
