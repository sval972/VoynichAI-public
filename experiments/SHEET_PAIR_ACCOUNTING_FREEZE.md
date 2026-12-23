_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Private spellings and equal-token pairs | internal arithmetic freeze

19 December 2026. Prepared before the one restricted aggregation permitted by the queue at bcf1c23ceb. No registration or test of a null. Use the exposed inventory represented by [E2393 Hand 3](../reports/E2393_PRIVATE_HAND_STOCK_DECISION.md) and the [E2394 full-block omissions](../reports/E2394_MATCHED_HAND_STOCK_DECISION.md). No samples or compound panels. Both readings share this evidence.

## Accounting and checks before access

A singleton has exactly one recorded occurrence and is necessarily among the 665 private types. Thus 665 minus the full singleton count S is exactly the number of repeated private types. On omitting one sheet, singletons on that sheet disappear, but types with exactly one occurrence left elsewhere become singletons if they previously recurred. The difference is losses minus gains. Zero difference can mean one loss offset by one gain or neither.

Let C count all unordered equal-spelling occurrence pairs by summing f(f−1)/2 over types. Each such pair survives 4 omissions if both tokens are on the same sheet and 3 otherwise. Consequently W = sum of the five omission pair counts − 3C counts within-sheet pairs, and C−W counts across. Independently, if Q sums squared frequencies, then sum of omitted Q minus 3Q equals the pooled sum of the squared within-sheet frequencies, by expanding each (f−fᵢ)². Subtract 2,024 and halve for W. Divide W by the sum of choose(capacity,2) over [the five sheets](../reports/PRIVATE_SHEET_SHUFFLE.md), 436,855, and C−W by the remaining 1,610,421 possible pairs. No independence or direction assumption.

[Inventions](../tools/sheet_moment_inventions.py) checked the identities against all labelled pairs on 6,561 allocations before the archive checks. Also verified both the singleton cancellation example and two inventories with identical type frequencies in all six panels and fixed line lengths but different recurrence across lines. Repeated private types bound the latter above. Compare with the [exploratory sampling limit](../reports/SAMPLED_LINE_RECURRENCE.md) without treating a bound as a count of recurring lines.

## Binding

[Hand 3 production](../tools/hand_stock_study_r02.py) counts every enrolled occurrence in each representation. Omission production removes the named sheet from the full roster and invokes the same panel routine. [Fit](../tools/three_stock_bounds.py) writes one multiplicity per type. Original production and published independent checks are trusted for that interpretation. No attempt to revalidate membership, order, spelling or spelling hashes.

Verified the first row at e7e34965d2, the other five at 06cb9180bf, and all six at 91e707fcce by tree metadata, including commit ancestry. Regular-file blobs in fixed read order with published tokens/types below.

| Literal file under results | Object | Totals |
|---|---|---:|
| E2393/r02/hand3_raw.json.gz | 3fda5b6cf2732cdb04db9a4fbf1046097cf1de00 | 2024/883 |
| E2394/r01/handomit_q20-1_raw.json.gz | 78cbbcf174c61db13cc9a56200d10b4d6c7a3fd1 | 1744/809 |
| E2394/r01/handomit_q20-3_raw.json.gz | 9f338e8f51ce40357c93ded1c1dfaa5a30f81e68 | 1636/713 |
| E2394/r01/handomit_q20-4_raw.json.gz | 123370f684e2fb7cd3069af04562010e05e8249d | 1709/757 |
| E2394/r01/handomit_q20-5_raw.json.gz | 8fcde41768f9f6fee886fd0a0d1c6aed5c39017a | 1557/752 |
| E2394/r01/handomit_q20-6_raw.json.gz | b7eaa307855c53a55d66fbd53cf053761383a923 | 1450/719 |

## One-shot procedure

Reader SHA-256 `a8d5b226f5a9c4794d3c7b3f7d7021975e0b425e611d3673e0dee3ed850da201`. Isolated owner Python, no project imports except the pinned generic job and runtime helpers. The fixtures and preflight modes passed. Generated whole-size substitutes were checked against direct labelled token comparisons. Substitution, truncation, trailing bytes, oversize expansion, wrong paths, nonarrays, type errors including booleans, nonpositive values and incorrect totals refused. Preflight checked runtime and exact tree entries without opening payloads.

Only after a clean local freeze and allowance check, once from the root:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" -I -B -S -X "pycache_prefix=$((Get-Location).Path)\tmp\moment-unused-cache" tools/sheet_pair_reduction.py once a8d5b226f5a9c4794d3c7b3f7d7021975e0b425e611d3673e0dee3ed850da201
```

