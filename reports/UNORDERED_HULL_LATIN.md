_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# What is left when no word matches are supplied?

**The unordered rule missed the practical bar.** At 315 Genesis tokens it recovered 9 of 544 novel Exodus types and 6 of 401 Leviticus types. The gains over simple shape matching were 5 and 3. Neither the total nor the gain reached ten per book by 315. All genuine calls were exact. Even after replacing a training type, three of the four altered inventory pairs still had a genuine mathematical isomorphism.

16 December 2026 · [Frozen design and equivalence proof](../experiments/UNORDERED_HULL_LATIN.md) at 465f097070. Same exposed sources and keys as [paired practice](ORDERED_HULL_LATIN.md). The mathematical criterion assumes two **complete** sets of distinct encodings of one unknown inventory. A supplied order, type alignment and frequencies were removed. A verified isomorphism allowed the comparison, but only unique colors were used for calls. The alternative used positions in single words uniquely identified by basis length and equality pattern.

### Genuine inventories

| Genesis tokens | Types | Matched words, shape → refined | Basis units | Matched units, shape → refined | Search visits |
|---:|---:|---:|---:|---:|---:|
|149|85|0 → 3|84|0 → 2|3,403|
|315|142|2 → 13|137|5 → 8|8,385|
|502|200|7 → 32|182|11 → 14|14,196|
|1,154|460|79 → 309|176|18 → 29|10,303|

Every complete match was checked in both directions by bijective unit assignment and exact set equality. Only a subset of units is necessarily identified by the conservative reader. Search visits depend on traversal order and never weight evidence.

| Tokens | Book | Excluded repeated types | New | Refined C/W/A | Shape C/W/A | Extra correct | Refined / paired correct |
|---:|---|---:|---:|---:|---:|---:|---:|
|149|Exodus|28|552|0/0/552|0/0/552|0|0/1 (0%)|
|149|Leviticus|18|409|0/0/409|0/0/409|0|0/0 undefined|
|315|Exodus|36|544|9/0/535|4/0/540|5|9/14 (64.3%)|
|315|Leviticus|26|401|6/0/395|3/0/398|3|6/11 (54.5%)|
|502|Exodus|51|529|26/0/503|16/0/513|10|26/31 (83.9%)|
|502|Leviticus|41|386|13/0/373|10/0/376|3|13/18 (72.2%)|
|1,154|Exodus|114|466|243/0/223|233/0/233|10|243/251 (96.8%)|
|1,154|Leviticus|76|351|152/0/199|147/0/204|5|152/155 (98.1%)|

C/W/A counts correct, wrong and abstained types. Only the final two sizes clear ten total per book. Neither clears ten additional in both. Larger sizes cannot rescue the early criterion. With the full 1,154-token calibration, the shape comparator alone already recovered 233 and 147 unseen types. The large recovery fraction relative to paired calls does not establish an independent historical result.

### One inventory entry replaced

* At 149, 315 and 502 the disturbance was **undetected**. Each altered pair admitted a verified isomorphism. For both methods and both books, all matching counts, search visits and C/W/A totals equal the corresponding genuine rows. Equal totals cannot establish identical predicted strings. No observed wrong novel call exposed the replacements.
* At 1,154 refinement rejected the pair. Each method made 0 correct, 0 wrong and 466/351 abstentions in Exodus/Leviticus respectively.
* No balanced but mathematically incompatible pair passed to a search rejection in these controls, and none was unresolved. Thus one disturbance was detected and three genuine membership failures were mathematically compatible. The [synthetic six-cycle](../tools/unordered_hull_tests.py) illustrates why a balanced signature alone cannot authorize a prediction.

Prediction digest, summary SHA-256 `798561b5f51f265336aa5e2c6a18a249ba643d0fde92513a254697ef8319b7ee`, [aggregate cross-check](../tools/common_hull_aggregate_check.py). Reader 1.359 CPU seconds, 26,288,128 bytes peak. Parent 0.5 CPU seconds through output check, 25,088,000 bytes peak.

