# E2440 | Do rare spellings link two sides beyond forced matches?

22 December 2026 · Exploratory development · **End this comparison.** Most apparent links were inevitable given the chosen constraints. Among the remaining types both readings exceeded the conditional mean, but by too little. Neither reached the required upper-tail rank.

[Plan and precedents](leaves/PLAN.md) · [Every class and all restrictions and omissions](leaves/C.md) · Exact laws · [Read-only checks](leaves/README.md)

## Where another answer is possible

Use the entire 55-leaf inventory. Within gathering, hand, section and variety, count a distinct spelling once if it occurs on exactly one recto and exactly one verso. This is local rarity. Multiple occurrences on either face are allowed. Group further by length and both edge letters. Hold the two lists of leaf numbers fixed and shuffle which verso goes with each recto. Do this independently within each group, treating repeated locations as labeled. No matching outcome was released before the two unordered margins and exact controls were frozen.

If one side occupies one leaf, or the two lists share no leaf, the match count is fixed. Otherwise choose a common leaf x, another recto y and another verso z, both different from x. Pair x to x and y to z. Exchanging those two versos destroys one or two matches and leaves the rest unchanged. This proves exactly which classes can vary. The minimum count in any class of n is the largest positive overflow of combined multiplicities beyond n, or zero if none. Only repeated copies of a single leaf can lack enough distinct partners on the other side in the graph of unequal pairings. Summing smaller multiplicities per leaf gives the maximum.

|Reading|All types / classes|Constant types|Observed matches / forced minimum|Variable types / classes|Variable matches / expectation|Excess per type|Exact tail|
|---|---:|---:|---:|---:|---:|---:|---:|
|IT|394 / 311|331 (84.0%)|188 / 172|63 / 22|16 / 151⁄12|.05423|.14243|
|ZL|333 / 268|280 (84.1%)|159 / 147|53 / 18|12 / 11|.01887|.41598|

Thus only 16.0% and 15.9% of types contributed to the test. Every forced minimum arose in a constant class. Same-leaf matches could range from zero to 28 and 24 in the variable sets. Distinct leaves on the same parchment sheet accounted for 36/394 and 28/333 types overall, or 36/224 and 28/187 among same-sheet links. In the variable classes they contributed 5/63 and 4/53 types.

We required excess at least .10 per variable type, exact inclusive tail at most .05 and strictly positive excess after each gathering deletion. Only the deletion check passed. Even before that check the counts had to reach 19 IT and 17 ZL. Related editions, earlier screening and a strong conditional reference limit generalization.

## How concentrated was the evidence?

Only five IT and four ZL gatherings contributed. Gathering 20 supplied 16/22 and 12/18 classes. Dropping it left four matches against 3.5 expected on 15 IT types, and four against 23/6 expected on 14 ZL types. Omitting individual leaves yielded excess from .01563 to .13636 IT and −.00203 to .10057 ZL. For every omission we removed the original types touching the excluded material, then recalculated mobility without admitting new spellings.

Exactly one occurrence per face gave 11/44 versus 8 expected IT and 10/38 versus 91/12 expected ZL. Requiring identical spelling and both complete address sets across readings left 20 variable types with eight matches against 4.5 expected. This subset's excess .175 and tail 17/576 come from the same observations in both readings. Selection for agreement changes the population. It cannot replace either full result.

## Arithmetic and sensitivity

Enumerate each variable class of at most four labeled types and convolve integer histograms. For an independent check count arrangements with j marked agreements for each leaf using the product of the two binomial choices times j factorial. Multiply the resulting combined coefficient of degree k by (n−k)! and invert the triangular binomial sums. Both methods agree, including the 6,10,4,4 invented example for zero through three matches. A second implementation reconstructed incidences, each omission and every conditional tail.

For power, track total matches and the largest single gathering excess. Total excess must exceed that largest excess. Independently, at each candidate total restrict each gathering to the counts that preserve this inequality and reconvolve. Under the uniform law exact pass probabilities were .01505 IT and .01503 ZL, jointly bounded by zero and .01503. Weighting each arrangement by nine to the power of its matches gave .99904 and .99786, jointly .99690–.99786. These bounds require no independence between editions. This is sensitivity to one strong planted preference. It cannot exclude weaker effects, establish page-content identity or identify a subject. No new registration or claim follows.
