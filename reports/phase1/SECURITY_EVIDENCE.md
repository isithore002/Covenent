# Security evidence

## Signed observations

- The rewards host deployed before the strategy realms. Its source query was identical after testing, and its commit path imports only the fixed registry and repository-owned packages.
- A direct account caller could not register as the equal realm. The registry recorded the equal strategy as `g10l7le72ex4ad3wewtl8gn8jrgzah72pa9ynlq2` with the developer address as namespace owner. Wrong-account approve, revoke, and participant-removal calls failed. A direct administrator signature did not confer that authority on the test probe during a realm-mediated removal request.
- A strategy changed an allocation in its local transition after submitting it. The stored amount remained 50. The probe also edited the participant weight in a snapshot and a proposal allocation in its local readback. It returned 777 from the edited copies while both host query results matched the pre-edit values exactly.
- The stored proposal’s freshness fields were enforced after policy, contributor, registration, and approval changes. Registration retirement and re-registration required a new host approval. Wrong-round execution aborted before commitment.
- Matching 50,50 allocation amounts produced different decisions in the two consumers. Rewards committed the proposed credits. Grants rejected under its 4,000 BPS policy, then successfully committed a separate 40,40 partial proposal without affecting rewards.
- A successful blockchain transaction can carry a rejection receipt. A chain-level abort leaves prior application state intact, as the [post-write rollback test](ROLLBACK_EVIDENCE.md) demonstrated.

| Signed operation | Height | Decision | Hash |
| --- | ---: | --- | --- |
| Deploy protected rewards host | 13 | Confirmed | `hZjYL4UTkssmSZ91SbeNA0IOGQGNGmojSAC7quRDw6w=` |
| Deploy equal strategy afterward | 17 | Confirmed | `gRyXusJieX95Z3mMhYJOAgWKemk47totr4iRnK7sCaM=` |
| Grants execute 50,50 | 99 | `ERR_RECIPIENT_LIMIT` | `03w//HMw+Ithd8+4qivlZM9w+OoZaTCwHhFrgVLh6e8=` |
| Rewards execute 40,61 | 103 | `ERR_BUDGET_EXCEEDED` | `SFd1VM+q0EwzkWsKhSaDHjJ2sKudTosD/yIklvtaRlk=` |
| Rewards freshness after contributor update | 165 | `ERR_STALE_REVISION` | `3GeRhTuVgy9Szpjclnt1I7WBABAOiT76rkYq5NSK4r0=` |
| Rewards freshness after policy update | 173 | `ERR_STALE_POLICY` | `9y4VpOMO+pPYZQY9CE8WzSzlqtIJaR/XemtRQ0Nf+Cg=` |
| Rewards execute after revocation | 183 | `ERR_STRATEGY_REVOKED` | `cxBsrOlWAsEloODz4JPW7l8m3lWvgkYL40TqKBH8F88=` |
| Rewards execute after reapproval | 187 | `ERR_STALE_APPROVAL` | `oz4vEpsIClPSay6I8xWU9DFFMlgXA4lZJqzjhiya1IQ=` |
| Rewards execute after registry revision | 195 | `ERR_STALE_REGISTRATION` | `Dvj4gjQP8jsNSuvFoRDFugM6mpes+Kigws3sRrT7nhI=` |
| Rewards commit equal | 225 | 50,50 | `aWXDcxe9ISHVKAu/b57xK00kCuSKNek4eguwCMZHlvc=` |
| Rewards replay | 227 | Aborted `ERR_REPLAY` | `2cps7/ZoydMrQJmi4e7jHWODY2lqUBH8iIykWQdGSJE=` |
| Rewards commit weighted | 235 | 25,75 | `wrYrYadI1SrJBwKbEkM4+fr2E1vXDfAAi8ySo0Pskkw=` |
| Rewards commit milestone | 241 | 75,25 | `tnD/nvRsmz/4aCB1A97nLN3warzaa/DEUH4i7xIXI9o=` |
| Grants commit partial | 245 | 40,40 | `7dMvcHaDqs5bCg/R1v18w0VSaoGGiaFBupLXfSMYoKw=` |

## Supported by inspection

The realm-owned state is private. State and policy operations receive only value inputs from the wrapper and use fixed-size tables. Policy bounds cap the BPS product at `10^13` and weighted products at `10^15`. Preparation checks cumulative balance overflow before writes. All round and proposal IDs stay monotonic after reclamation. Callback exclusion is an architectural decision. The tests exercise specified boundaries and do not establish a formal proof for every VM path.

## Open

The pinned VM’s transaction boundary is trusted. The injected failure proves rollback at the exercised point. Arbitrary callback storage isolation remains unverified and unused. Account recovery, high-volume gas and storage costs, real Onyx account funding and namespace control, and public signed execution remain separate evidence. [Full transaction index](TRANSACTIONS.tsv)
