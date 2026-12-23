# A possible compound does not distinguish written words from planted expansion

17 December 2026 • **All four decision cells missed.** At both 315 and 1,154 tokens the rule would prove literal-only in **0/10** unchanged blocks in each language. It would find compounds in **10/10** blocks for the frequent-pair planting. For the all-doublet cycle it would find them in **0/10** Latin and **2/10** Gothic blocks at each size. Each of the three rates needed at least 8/10 in a cell. Do not use these classifications to detect how a sample was generated.

## What was measured

[Freeze](../experiments/SCALE_TRAIN_DIAGNOSTIC.md) 33abf928d4. Previously exposed [TRAIN sources and licensing](../experiments/SPELLING_TRAIN_PRACTICE.md), UD r2.15 Index Thomisticus and Gothic-PROIEL, CC BY-NC-SA 3.0. One verified calculation on the first 11,540 eligible forms in each. Original case, alphabetic tokens, no multiword components, omitted sentence initials, all eligible parts of speech. The ten largest blocks per language are disjoint by occurrence. Prefix sizes and arms reuse them. Blocks can share spellings. The two worked collections do not define a population.

Each unchanged prefix has n observed signs. Pair changes the most frequent sign into itself followed by the second most frequent. Cycle replaces every sign by itself and its cyclic successor in sorted order. Oracle selection resets per prefix. Both are reversible on whole words and use exactly n pieces. The checks inverted every spelling in order and verified use, inventory, types and lengths. Anonymous counts preserve each block separately. One pass took 5.22 CPU seconds. All eight aggregate rows and decisions were rechecked against the stored block counts. No cap or verification failure.

## Classifications predicted from the definitions

At budget n the documented candidate search finds a compound if and only if some sign can be covered by just one compound bearing it, with all other signs available literally. The common-neighbor and repeated-core conditions are exhaustive **for this case**. Independently, enumerate every compound containing that sign in a shortest containing word, then check tilings backwards on all containing types. Other types are literal. Both tests agreed on every sign.

Without a hit, each singleton requires proof by a one-sign word, the conditional rank plus disjoint-neighbor bound, or saturated conditional rank with failed candidate. The independent diagnostic checks these until the first unproved sign, with equal-size cover checks on any required matchings. This gives matching lower and upper counts for each classification conditional on completed exact execution of those definitions. No operational execution or omission exercise is implied. The separate peeling certificate (empty remainder and no hit) gave zero literal proofs in any arm. It cannot replace the forcing rule.

Each cell below is **literal-only / compound / unresolved** out of ten. Types are distinct within prefix, shown as range and sum over blocks. The final column counts unchanged blocks in which every successful sign occurs just once, by all occurrences then by counting each spelling type once. Both hapax-only counts were zero in each planted arm.

| Language | Tokens/block | Types range · sum | Unchanged | Pair | Cycle | Hapax only |
|---|---:|---:|---:|---:|---:|---:|
| Latin |149|75–100 · 903|0/10/0|0/10/0|0/1/9|0 / 0|
| |315|139–182 · 1613|0/10/0|0/10/0|0/0/10|0 / 0|
| |502|192–276 · 2352|0/10/0|0/10/0|0/0/10|0 / 0|
| |1154|338–553 · 4280|0/10/0|0/10/0|0/0/10|0 / 0|
| Gothic |149|93–116 · 1054|0/10/0|0/10/0|0/4/6|2 / 2|
| |315|178–208 · 1935|0/10/0|0/10/0|0/2/8|3 / 5|
| |502|259–308 · 2845|1/9/0|0/10/0|0/2/8|2 / 4|
| |1154|531–608 · 5691|0/10/0|0/10/0|0/2/8|1 / 2|

A valid compound alternative on literal words is a genuine possibility. The results cannot be explained solely by signs appearing once. A cycle hit need not recover the planted pieces. Each sign occurs in two distinct planted pieces, even for n=2. Every proper nonempty sign subset has more incident planted pieces than signs because at least one incoming cycle edge starts outside it. All n signs together see exactly n pieces. Hence the [minimal-set proof](INVENTED_MINIMAL_INCIDENCE.md) allows this structure. Every surviving word initially meets at least two signs. No peeling can start. Without a simpler alternative the candidate search misses the known witness, while the witness itself precludes literal-only.

## What rank still tells us

Full rank forces minimum book size n, even where two different books achieve it. Pair is an invertible column addition. Cycle multiplies by I+P, where P is the shift. A null vector alternates signs around the cycle, giving dimension zero for odd n and one for even n. Thus rank can fall by at most one, with exact loss one for even n and zero for odd n when original rank is full. A rank loss does not prove that fewer entries suffice.

| Language | Tokens | n range | Unchanged and pair rank · full blocks | Cycle rank · full blocks | Blocks with rank >20 / >22 / >24 |
|---|---:|---:|---:|---:|---:|
| Latin |149|17–21|17–21 · 10|17–21 · 4|2 / 0 / 0|
| |315|20–21|20–21 · 10|19–21 · 3|3 / 0 / 0|
| |502|20–21|20–21 · 10|19–21 · 4|4 / 0 / 0|
| |1154|20–21|20–21 · 10|19–21 · 8|8 / 0 / 0|
| Gothic |149|23–31|23–31 · 10|23–31 · 7|10 / 10 / 8|
| |315|24–33|24–33 · 10|23–33 · 4|10 / 10 / 9|
| |502|24–39|24–38 · 9|23–38 · 4|10 / 10 / 9|
| |1154|25–46|25–46 · 9|25–45 · 5|10 / 10 / 10|

In every cell the last three counts were identical for all three arms and equaled the numbers of blocks with **n** above those thresholds. When n is small enough the literal book already fits. Exceeding a threshold by alphabet size alone is insufficient for exclusion in general. Here rank supplies the exclusion whenever it is possible at those cutoffs. No letter, manuscript prediction, scope change or release follows.
