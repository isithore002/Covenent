# Phase 2 review findings

## Address canonicalization

**Confirmed and corrected.** The pinned Gno address validator accepts an all-uppercase Bech32 spelling. The host compared raw address values when looking up participants and balances. The Phase 2 Gno test failed against the old validator. The corrected validation requires the lowercase `g1` prefix and retains Gno's checksum and format validation. After the fix, the unit regression passed, and the signed contributor operation rejected a non-canonical encoding. The local release candidate uses fresh realm deployments. [Pre-fix test transcript](../../.local/phase2-address-before.txt) · [Post-fix Gno tests](../../.local/phase2-post-unit.txt)

## Native approval status

**Confirmed and corrected.** The original detail view displayed the stored record as approved even if the registry had retired or replaced that registration. Execution already used the current registry record. Both consumer detail views now report effective approval from the stored reference and the live registry value. The overview explicitly labels its entries as approval records. Signed checks verified revision changes, retirement, re-registration, and independent host reapproval.

## Limits and residual risks

- The bounds of four policies and sixteen lifetime credited addresses are intentional Phase 1 design limits. The signed workload filled both. Existing policy slots remain editable. Existing recipients can still receive credits at full balance capacity. A new recipient requires a different deployment design if more than sixteen distinct credited addresses are needed.
- Authority remains tied to a single administrator per host. Key rotation and governance are separate design work. Phase 2 retained the two-phase design and supplied no strategy callbacks to execution.
- Loopback performance measures the checked scripted workload. Public fee estimates, public namespace availability, real signer permissions, concurrent public traffic, and imports beyond the reviewed protocol remain outside this run.
- The tested VM commits across transactions through its existing rollback mechanism. The original and extended rollback checks used separate local chains with temporary instrumented source and verified persisted state by fresh reads. These checks establish behavior at the exercised locations.
