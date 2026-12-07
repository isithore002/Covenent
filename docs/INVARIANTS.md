# Phase 1 invariants

| ID | Invariant | Evidence |
| --- | --- | --- |
| I1 | Total credits for a proposal stay within the current round budget. | Signed `40 + 61` rejection, followed by balance readback. |
| I2 | Committed allocations are positive integers. | Unit invalid amounts and signed negative and zero receipts. |
| I3 | Only host-eligible recipients may receive credits. | Signed invalid and unknown recipient rejections. |
| I4 | Each allocation stays within both policy caps. | Unit absolute limit, signed basis-point limit and differing grant policy. |
| I5 | Recipient duplication cannot bypass limits. | Signed duplicate rejection and zero balance change. |
| I6 | A proposal binds round identity, round and policy revisions, and both approval and registration revisions. | Signed wrong-round, contributor-change, policy-change, revocation, reapproval, and registry-revision checks. |
| I7 | A round commits once and issued IDs cannot revive. | Signed replay, competing execution, closed round, archival and ID checks. |
| I8 | Strategy code cannot gain host authority from the origin signer or returned data. | Signed realm-mediated admin call and input/output copy checks. |
| I9 | Failed execution leaves the ledger intact. | Signed policy rejections and mid-write fault with exact persistent readback. |
| I10 | Approval and revocation belong to each individual host administrator. | Signed two-host permission checks and unauthorized approve/revoke calls. |
| I11 | Math cannot overflow or underflow through allocation input. | Unit signed extremes, maximum BPS product and ledger overflow, plus signed large second allocation. |
| I12 | Storage growth is bounded and operational slots recover. | Full proposal store in unit testing, signed registry, host approval, round, and outstanding proposal saturation. |
| I13 | Commitment uses the validated stored transition. | Signed payload mutation probe and successful receipt plus independent balance readback. |
| I14 | Relevant admin changes invalidate old proposals. | Signed stale round, policy, approval, and registration results. |

See the [test matrix](../reports/phase1/TEST_MATRIX.md) for coverage and limits.
