# How many recorded words would have to change to weaken E2389?

**At least 79 of 4,796 agreed occurrences under literal EVA (1.65%), or 81 under compound units (1.69%).** Below those counts at least one released certificate still excludes a 44-entry table. Reaching the count merely removes this guarantee. It neither produces a cover nor shows that those occurrences were transcribed incorrectly.

Each spelling must disappear completely to save its charge. For a type appearing seven times this costs seven word substitutions. At width 44 I kept the original budget of each role's 44 most valuable pieces, even after removing words. This gives the proposed table every benefit of the deletions. I also ignored any new types introduced by the corrections. The integer optimization maximizes the removable charge at each token cost. The proof still holds when the remaining charge **strictly exceeds** the original budget. Equality is enough to silence that test.

| Inventory | Occurrences | Price proof learned for zero type drops | One drop | 2% type drops | Guaranteed minimum substitutions |
|---|---:|---:|---:|---:|---:|
| Agreed literal | 4,796 | 77 | 79 | 78 | **79** |
| Agreed compound | 4,796 | 80 | 81 | 81 | **81** |
| IT literal | 4,980 | 96 | 93 | 95 | 96 |
| IT compound | 4,980 | 97 | 98 | 97 | 98 |
| ZL literal | 4,980 | 95 | 96 | 94 | 96 |
| ZL compound | 4,980 | 100 | 98 | 100 | 100 |

All three price schedules were applied to the full original inventory. Their labels identify how each schedule was obtained. For the strongest agreed literal schedule the margin was 264,726. With 78 substitutions at most 264,698 could be removed. With 79 the maximum reached 267,124. For the compound one-drop schedule the margin was 277,054. Eighty substitutions could remove at most 276,735; 81 could remove 279,230. Each maximum is exact under the stated optimistic budget.

The strongest individual minimum is valid for all proofs together, because every exclusion would have to fail. The optimizing deletion sets can differ. Adding the minima across schedules, transcriptions or unit conventions would overcount. The raw-to-compound implication on identically counted types gave no further improvement. A second calculation independently enumerated the cuts and grouped equally frequent types, taking the largest charges within each group. Both dynamic programs also matched exhaustive enumeration on small cases, including equality. Exact margins and neighbors · [Calculations](../tools/stock_occurrence_bound.py) · [Original verdict](E2389_THREE_STOCK_DECISION.md)

This exploratory corollary uses the already released ledger. Each change here affects one recorded word at one fixed location. A line misalignment, a word merge, or a systematic sign convention can affect multiple locations in one operation and needs a different unit of error.
