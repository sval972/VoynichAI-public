# How many physical offers did the witnesses share?

**The released records permit 0–74 identical offers.** There were 151 IT offers across 16 sheets and 76 ZL offers across 11. A shared offer requires both physical word locations and the same internal cut. On each sheet its count is bounded above by the smaller witness count. The upper bounds sum to 74. In particular, at least 77 IT and two ZL offers lack an identical offer in the other witness. The records establish no positive lower bound.

| Sheet | IT | ZL | Maximum shared |
|---|---:|---:|---:|
| 13:79 | 5 | 5 | 5 |
| 15:87 | 6 | 4 | 4 |
| 1:2 | 1 | 1 | 1 |
| 20:105 | 27 | 12 | 12 |
| 20:106 | 34 | 18 | 18 |
| 20:107 | 41 | 21 | 21 |
| 3:17 | 2 | 3 | 2 |
| 3:20 | 4 | 1 | 1 |
| 4:27 | 3 | 3 | 3 |
| 5:36 | 3 | 4 | 3 |
| 6:44 | 10 | 4 | 4 |
| Five sheets contributing only IT | 15 | 0 | 0 |

The original selection used addresses when ordering pairs. It discarded these addresses from the list it hashed. Each witness has one digest over its ordered list of sheets and four spellings per offer. The release stores neither per-offer addresses nor per-offer comparisons. Its independent replay authenticated the two totals at the time. The digest cannot identify which offers intersect.

Even assuming the maximum overlap on every sheet, the saved accuracy counts permit ZL to have from 19 fewer to 29 more correct choices on the 74 shared offers. For each witness, at most all its correct choices or all shared offers can be correct in the intersection. At least the correct choices exceeding its unshared offer count must fall inside. Both bounds use sheet-specific counts. These are outer bounds from recorded marginals. The true overlap and the direction of a within-offer difference remain unresolved. E2390’s joint failure stands. [Released result](../results/E2390/result.json) · [Independent replay receipt](../results/E2390/audit.json) · [Aggregate calculation](../tools/pairing_saved_overlap.py)
