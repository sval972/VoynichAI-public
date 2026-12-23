# Could two transcriptions use one small inventory underneath?

17 December 2026 • Algebraic consequence of [E2289](E2289_READING_PARITY_BOUND_REPORT.md), no new observation. **Even allowing different maps in each physical group, 26 shared units require at least 142 exceptions in 1,460 retained FSG/IT line tails and 44 in 648 FSG/ZL tails.** The equal-word-count subsets alone force 61 and 6 respectively. The two readings share material and must stay separate.

## Why the ceiling on rank changes

Suppose each retained pair covers the same underlying units. Let C count them by row modulo two. Each of K unit kinds makes one fixed joint count contribution, possibly silent or shared. Each side can reorder arbitrarily. Give the pair any constant count offset. Append a 1 to the joint output Y. On conforming rows [Y,1] factors through [C,1], rank ≤K+1 over GF(2). The published augmented rank r includes exactly this constant column up to permutation. Changing e rows adds rank at most e. Every packet therefore forces max(0,r−1−K) exceptional rows. The bound concerns effective count dimensions and hence a necessary number of fixed kinds. It cannot identify their strings.

E2289 instead assumed a direct FSG-to-EVA map. Its r−rank(X) deduction, X including 1, is unavailable when FSG can lose distinctions. For example one latent kind with FSG silent and EVA retaining a sign gives the same FSG but distinct EVA on one and two occurrences. No direct deterministic conversion works, yet one latent kind suffices. Agreement modulo two can also hide a discrepancy of two copies. A different offset on just one row may add a dimension with no extra unit at all. Context-dependent state, partial recording, mismatched retained spans and transcription choices are enough to break the common fixed-count hypothesis. The first original word was discarded separately. Even equal word counts do not secure alignment. These are affected tails under assumptions, not identified mistakes, language evidence or requirements on physical glyphs.

## Packet results

In each row below the first four numbers are minimum K **not excluded** with 0%, 1%, 5%, 10% exceptions rounded down, for that panel's released packets. The remaining seven are minimum exceptions for the indicated K. Common permits one offset pair and one pair of maps. Local permits each group its own offset pair and maps with the same size cap. Passing an inequality does not establish feasibility.

| FSG with / selection | Tails | Model | K at 0/1/5/10% | 20 | 22 | 24 | 25 | 26 | 30 | 32 |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| IT all |1460|Common|37/34/32/30|470|398|326|290|254|112|54|
| | |Local|36/33/29/26|316|255|197|169|142|43|17|
| IT equal |1057|Common|36/33/30/27|283|231|179|153|127|36|12|
| | |Local|36/32/27/24|167|125|89|74|61|20|9|
| IT unequal |403|Common|38/37/35/33|162|142|122|112|102|62|42|
| | |Local|36/33/27/22|48|36|28|24|21|9|5|
| ZL all |648|Common|36/33/30/27|175|143|111|95|79|23|9|
| | |Local|35/32/28/24|103|83|63|53|44|16|5|
| ZL equal |490|Common|32/30/27/25|105|81|57|45|33|3|0|
| | |Local|31/27/23/20|49|30|13|8|6|1|0|
| ZL unequal |158|Common|37/37/35/33|64|56|48|44|40|24|16|
| | |Local|18/17/13/11|0|0|0|0|0|0|0|

The local table below gives the count of groups forcing at least one exception, followed by the **lowest** remaining floor/denominator after removing one entire group. Groups with zero floor still enter. Columns use the same K.

| Reading / groups |20|22|24|25|26|30|32|
|---|---|---|---|---|---|---|---|
|IT all / 45|20 · 273/1340|19 · 218/1340|18 · 166/1340|17 · 141/1340|16 · 117/1340|10 · 30/1340|4 · 9/1340|
|IT equal / 44|17 · 141/971|14 · 103/971|12 · 71/971|11 · 58/971|10 · 47/971|5 · 14/1008|3 · 5/1008|
|IT unequal / 44|6 · 32/365|4 · 22/365|4 · 16/365|3 · 13/365|3 · 11/365|2 · 3/365|2 · 1/365|
|ZL all / 43|10 · 88/598|10 · 70/598|10 · 52/598|9 · 43/598|9 · 35/598|6 · 11/598|3 · 2/598|
|ZL equal / 43|10 · 38/450|9 · 21/450|5 · 6/450|2 · 2/450|2 · 1/450|1 · 0/450|0 · 0/450|
|ZL unequal / 33|0 · 0/139|0 · 0/139|0 · 0/139|0 · 0/139|0 · 0/139|0 · 0/139|0 · 0/139|

**Separate logical cross-check.** A solution covering all tails must satisfy both disjoint count strata too. In particular the unequal subset alone raises the common zero-error requirement for the entire IT sample to at least 38 and ZL to at least 37. For the displayed K the stronger of ALL and equal plus unequal changes only ZL common at 30 and 32, to 27 and 16. Never add ALL to either subset. These implications leave the separately frozen packet inversions above intact. No reconstruction of new partitions, omitted-group joins or comparisons by individual address.

## Evidence

[Freeze](../experiments/SHARED_PARITY_COROLLARY.md) 869d33ed0e • aggregate counts. Verified the six originally reported common/local floors (IT 457/326, 270/182, 153/44 and ZL 170/105, 104/55, 62/0), group counts and omissions, matching publication and producer/auditor object identities. Same narrow TRAIN scope. Used only published ranks and partition checks. Invented checks covered erasure, different offsets, parity collisions, single-row rank increments and exhaustive tiny disjoint packings. One pass, no new ranks or reread of the underlying work.

For each cohort common uses the strongest pairwise-disjoint sum among both released partitions, verified by an independent equal-weight obstruction on conflicting packet pairs. At the seven displayed K the pooled partition alone already attains it. Local uses only the group packets. Rank histograms independently reproduce sums and group omissions. In the counts file each row is [N, groups, common/local thresholds, results by K], each result [common, local, affected groups, worst remaining fraction as counts, pooled alone]. No source keys retained. The natural next distinction is whether matched spans and fixed offsets are defensible. The arithmetic cannot decide that question.
