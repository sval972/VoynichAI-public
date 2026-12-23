# Known word pairs can force outputs for previously unseen spellings

**The first qualifying size was 315 paired tokens.** Compared with whole-word stitching, the free hull gave 11 additional correct Exodus types and 10 additional Leviticus types at that size. No genuine forecast was wrong. Coverage was small, 14/544 and 11/401. Bad alignments could survive at smaller sizes.

16 December 2026. [Protocol and proof](../experiments/ORDERED_HULL_LATIN.md) frozen at 225ecf4111. [Common-source decision](COMMON_HULL_DECISION.md). One exposed public Latin edition, earlier normalized positions only, two planted anonymous codes. No text or plaintext key was given to the reader. These are exact encodings of new **types**, not translations. Each book supplied 1,154 tokens and yielded 580 and 427 types respectively. Sizes are nested, books share a tradition, and normalization can collapse spellings.

### Genuine paired training

Repeats show excluded types / positions. Both methods score every remaining type once. Each method cell shows correct / wrong / abstained. The comparator checks all cuts into whole calibration words. Every such prediction matched the hull prediction.

| Genesis tokens / types | Query book | Repeats | New | Hull | Whole words | Gain |
|---|---|---:|---:|---:|---:|---:|
|12 / 11|Exodus|7 / 148|573|0/0/573|0/0/573|0|
|12 / 11|Leviticus|3 / 122|424|0/0/424|0/0/424|0|
|48 / 35|Exodus|15 / 185|565|1/0/564|1/0/564|0|
|48 / 35|Leviticus|7 / 184|420|0/0/420|0/0/420|0|
|149 / 85|Exodus|28 / 229|552|1/0/551|1/0/551|0|
|149 / 85|Leviticus|18 / 207|409|0/0/409|0/0/409|0|
|315 / 142|Exodus|36 / 264|544|14/0/530|3/0/541|11|
|315 / 142|Leviticus|26 / 228|401|11/0/390|1/0/400|10|
|502 / 200|Exodus|51 / 315|529|31/0/498|3/0/526|28|
|502 / 200|Leviticus|41 / 271|386|18/0/368|1/0/385|17|
|1154 / 460|Exodus|114 / 513|466|251/0/215|11/0/455|240|
|1154 / 460|Leviticus|76 / 419|351|155/0/196|5/0/346|150|

### Wrong pairing everywhere for the first equal-length type pair

| Tokens | Compatibility | Exodus, each method | Leviticus, each method |
|---|---|---:|---:|
|12|Accepted|0/0/573|0/0/424|
|48|Accepted|0/1/564|0/0/420|
|149|Accepted|0/1/551|0/0/409|
|315|Refused|0/0/544|0/0/401|
|502|Refused|0/0/529|0/0/386|
|1154|Refused|0/0/466|0/0/351|

The first perturbation was silent in both books. At 48 and 149 only Exodus exposed it, on the sole prediction. The same repeated error need not provide independent evidence. At the last three sizes the training contradiction blocked all predictions before grading. No wrong pairing was chosen from the results. Compatibility cannot certify a historical alignment.

### Evidence and decision

Sealed calls commitment precedes formation of grading targets. Aggregate SHA-256 `1794b4ff37139db5150349b678440cd8235d04f6f6f52c81746c86e73dd31d76`. Verified totals, repeated and unseen type partitions, abstentions, call digest and paired gains from this aggregate alone. Reader 1.469 CPU seconds, peak 27,938,816 bytes. Parent 0.469 CPU seconds through output, peak 25,903,104 bytes.

**Practical lead on planted pairs only.** [E2319](../experiments/E2319_INVERSE_RECORDING_UNITS.md) used transcription ranks and fitted maps, with uncertain physical alignment and possible silence. [Psalm witnesses](PSALM_FOCAL_BLIND_ALIGNMENT.md) have editorial and variant readings. Expanded agreement there selected on the answer. [Historical label assessment](FOURTH_NAME_GRADE_GAP.md) found no independent plaintext alignment. None establishes even a block of matched complete source words, including repeats under two fixed injective codes, with further independent outputs to grade. The tested size is an empirical milestone, not a universal minimum. Transfer remains blocked.
