# E1689 — The page-level novelty floor survives favorable order on reused pages

VAL_EXPOSED_NEVER_TRAIN_DESIGN.

## In plain language

The earlier training study found that first draws under the fresh
spelling rule already produce too many unfamiliar words. We gave
the model two advantages on the reused validation pages. It could
use the full training vocabulary and choose the most favorable
starting position for each word shape. Every later word could be
familiar for free.

Even then, the page-level model predicted too many unfamiliar words.
The gap is about 62 per 1,000 in ZL and 36 in IT over each full
admitted reading. It survives on the same positions in both readings.
When the model can start once per physical group instead of once per
page, the result is unresolved across the full readings. The study
therefore isolates a problem with page-local starting conditions under
this fresh spelling law. The pages were previously used. The next
training-only question was selected before this access.

## Frozen evidence

PAGE_ORDER_FREE_FLOOR_VIOLATION, AUDIT_PASS 1.137e-13.
Freeze b03a53cade9265b570b1e98ce124df7daf6e5d7d.
All cohorts have 17 physical groups. The common cohort has 965
identical admitted positions, drawn from 223 identical complete
retained tails. Native admissions are 1,359 ZL and 3,303 IT.
Group-bootstrap ranges describe floor minus observed novelty, in
units per 1,000 admitted words.

| View and cohort | Observed | Page floor and gap range | Group floor and gap range |
| --- | --- | --- | --- |
| ZL native | 348.799 | 411.009, +62.211 [26.282,104.408] | 374.042, +25.244 [−15.576,73.372] |
| IT native | 288.490 | 324.321, +35.831 [3.477,72.773] | 281.223, −7.268 [−38.894,29.144] |
| ZL shared | 338.711 | 439.169, +100.458 [66.108,136.528] | 412.765, +74.053 [30.782,117.488] |
| IT shared | 253.331 | 388.533, +135.202 [94.592,177.691] | 366.320, +112.989 [67.666,161.811] |

The page floor passes every frozen test, including conditional
lower-tail upper bounds .00007985/.00018914 (native) and
6.05e-8/4.27e-13 (shared). The group floor misses the full-cohort
criteria. Shared positions can have different membership under the
two separately fitted stocks. Removing the seed-order requirement
makes this a stronger page-start constraint under the declared
fresh law, literal units and admitted layout. Broader priming,
a different fresh law or physical representation changes remain
outside the tested implication.

The two derived TRAIN and four protected ledger passes are consumed
and closed. Existing standing grant only, exact 17 groups/34 pages
excluding f57. No STA, other VAL, FINAL, provider TEST, raw, images,
external input or retry. Source checks used literal checksums and a
manual folio reconciliation because the bounded index only accepts
numeric document pages. Both phases under 3.6 s and 98 MB.
Related, previously reused evidence supplies no pristine
confirmation, historical writing order, semantic evidence or
certified intermediate breakthrough.
