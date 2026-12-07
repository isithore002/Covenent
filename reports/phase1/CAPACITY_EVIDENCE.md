# Capacity and recovery evidence

| Bound | Result |
| --- | --- |
| 8 registry metadata records | Five active and three invited records filled the table. A fourth spare invite aborted. Retiring a spare invitation released its record and allowed a new invitation. |
| 4 host approvals | After four approvals, a fifth aborted. The host revoked the milestone approval, approved the copy-test realm, then revoked it and reapproved milestone. |
| 2 pending proposals per strategy and round | Proposal IDs 21 and 22 filled equal’s quota in rewards round 4. The next submit aborted. After cancel and prune of 21, the next valid proposal received ID 23. Executing ID 21 aborted. |
| 4 live round slots | Round creation with four occupied slots aborted. Archiving committed round 1 freed a slot. The ensuing round received ID 5 and an attempt to replay round 1’s proposal aborted. |
| 12 host proposal and receipt records | The Gno state-engine unit test filled all twelve, rejected an additional submission, cancelled and pruned proposal 1, accepted proposal 13, and confirmed ID 1 was unavailable. |

| Signed checkpoint | Height | Hash |
| --- | ---: | --- |
| Fifth approval denied | 75 | `0CvgJY4TC0NvmGBSy7q4tgaC1Ss0pe1hGCgnxenP3Kc=` |
| Fifth live round denied | 249 | `4jooVqXG1YfRDodBjt+V+CA2NN3Dsca02RGGyW8zI5E=` |
| Third pending proposal denied | 255 | `A8Wr9xr7IIil6r6ycZzDYFJhBg4k7xcJmoko+8VwyVE=` |
| Cancel proposal 21 | 259 | `avgwCdK4blG2TE6zE8lGoQfCCpI/1bzb+/mPkcAFy/0=` |
| Prune proposal 21 | 261 | `KNAvNS10wJn2k67O0m3ZnHxZdocfM7kK5txiiDhM8SY=` |
| Submit proposal 23 | 263 | `y3IdJElox8OQFwcngIUmPqvevwuKZQ3AGjly8kThbZo=` |
| Archive round 1 | 271 | `rKNB13c1tPhD/mM4ng9nO8GHth8HGQ+pJ8gNFB+xSOU=` |
| Create round 5 | 273 | `5KTAKj854gHHnEs3w2Vp1ddk1ioOj24beVm/SMtc11s=` |
| Registry saturation | 283 | `QTdDTsV+aEaJb1bTwI3QHsqKjnD/dUBSIc1Z8uvGPkI=` |
| Retire spare invitation | 285 | `BfO+RNC4ZwF8+PMacDkhckw6yeQVDQBnNahnFJ6nOBg=` |
| Accept the new invitation | 287 | `wwSDJzRpQN/X7QgUBQP1488iZDHf6RTxgxEdCznzuug=` |

Native results recorded `-4,523` bytes at round archival and `-250` bytes at spare invitation retirement. Archived rounds and pruned receipts are available through retained off-chain evidence and chain transaction history. The host keeps cumulative balances and issued-ID counters. Storage scans have fixed table bounds. The four-participant and four-allocation limits and metadata length limits are enforced in code. The allocation count overflow was exercised on-chain. The lifetime balance and policy tables were not filled in the signed run. [Full transaction index](TRANSACTIONS.tsv)
