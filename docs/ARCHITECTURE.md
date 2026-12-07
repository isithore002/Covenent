# Covenant protocol architecture

| Module | Responsibility |
| --- | --- |
| `p/.../types` | Bounded value ABI for metadata, policies, snapshots, proposals, and receipts |
| `p/.../policy` | Deterministic allocation validation and stable reason codes |
| `p/.../sdk` | Strategy proposal construction and deterministic integer allocation |
| `p/.../host` | Shared state machine and ledger operations over host-owned storage |
| `r/.../registry` | Global, invitation-bounded strategy records and monotonic registration revisions |
| `r/.../rewards` and `r/.../grants` | Independent authorization, state ownership, and native rendering |
| Strategy realms | Independently deployable computation. The validation fixture sends controlled malformed proposals. |

Both consumer realms keep a private instance of `host.State`. Their only realm dependency is the fixed registry. Strategy realms import host APIs and the SDK. The shared state engine makes neither a realm call nor a callback. See [ADR 001](decisions/001-execution-model.md) and [ADR 002](decisions/002-realm-authority.md).

## Registration and freshness

The registry administrator invites a canonical address-based realm path. The deployed realm registers by crossing into the registry. Its namespace account can update bounded version and label metadata. Retirement releases a slot. A new path always has a distinct identity, and retiring and re-registering the same path yields a strictly newer registry revision.

Each host approves an exact strategy address, path, and registration revision. Removing an approval frees a slot. Approving again issues a new host approval revision. Participant changes advance the revision of every open round using that host’s participant set. Policy updates advance the policy revision used by all rounds referring to it. Submission captures the approval, registration, round, and policy versions. Execution checks them against current host state.

## State transitions

| Record | Transition | Effect |
| --- | --- | --- |
| Round | `OPEN → COMMITTED` | Validated credits applied, remaining budget and commitment marker stored |
| Round | `OPEN → CANCELLED` | Administrator closes the round, pending proposals cannot commit |
| Proposal | `PENDING → COMMITTED` | Operator, committed credits, and execution revision recorded |
| Proposal | `PENDING → REJECTED` | Reason and operator recorded, round and balances kept intact |
| Proposal | `PENDING → CANCELLED` | Administrator cancels an outstanding proposal |
| Terminal record | Pruned or archived by administrator | Slot reclaimed, IDs never reissued and balances retained |

`ExecuteProposal` authenticates the operator and reads the stored proposal. It obtains current registration from the pinned registry path. The private state engine checks round and proposal status, both permission revisions, and the current snapshot and policy. It prepares the complete balance update before writing it, finalizes the round marker, and records the receipt in the same transaction. Authorization failures and retries of terminal proposals abort. A failure after a write depends on Gno’s transaction rollback, exercised by the [rollback check](../reports/phase1/ROLLBACK_EVIDENCE.md).

## Allocation

Budget and caps use integers. The effective recipient cap is the lower of the policy’s absolute maximum and the floor of original budget times the basis-point limit divided by 10,000. `RequireFull` explicitly controls whether unused credits are permitted. The SDK redistributes capped proportional amounts, then distributes indivisible credits by largest remainder with snapshot slot order as the tie-breaker. Zero weights or milestone points exclude a recipient from the relevant strategy’s proposal while eligibility still belongs to the host.

Round views show round metadata and current participant, policy, and balance data. Historical allocation amounts and applied versions are available in the associated proposal and receipt until authorized pruning. Host overviews list stored approval records. The detail view compares those records with live registry data to distinguish effective approvals from retired or stale registrations.
