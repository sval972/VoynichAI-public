# A small number of broken boundaries can weaken the expansion limit

**Park the full goal.** On the [frozen inventions](../experiments/FRAGMENT_PRICE_SCALE.md), only one of four required comparisons rules out expansion by 25% with the specified damage allowances. The other three leave room in the bound. They do not demonstrate a code realizing that expansion. No adjustment or application follows.

Use K equal to the number of observed signs n. Allow an exceptional unit in up to one percent of the word count, rounded up, and separately the same number of breaks inside emissions. These are counts of possible faults, not simulated error rates. N is observed length. U is the minimum number of original units compatible with this model. To rule out N/U ≥ 1.25 requires a lower bound strictly above 4N/5.

|Words|Channel|K|Each allowance|N|Price-one lower|Verified lower|Needed|Constructed upper|N/U at most, rounded up|
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
|315|Literal|20|4|1971|923|1575|1577|1971|1.2515|
|315|One extra marker|21|4|1972|884|1460|1578|1967|1.3507|
|1154|Literal|20|12|7290|3374|6177|5833|7290|1.1802|
|1154|One extra marker|21|12|7291|3221|5722|5833|7286|1.2743|

## What still follows

* With no allowance or with just one exception and one internal break, all four exclude 25% at K=n. In the latter case the bounds on N/U are 1.0884, 1.1648, 1.0225 and 1.0994 in table order. These are consequences for these lists only. The sample sizes are nested. A single inserted marker also enlarges n, so this does not isolate the effect of the additional sign at a fixed budget.
* The strongest verified evidence in the table comes from [pricing exceptional uses and edge fragments](FRAGMENT_PRICE_PROOF.md). Just giving additional dictionary entries was weaker here. The literal long list with zero allowances is pinned exactly at 7,290. At K=n+2 and full allowances the lower bounds on those four rows are 1,322, 1,237, 5,244 and 4,789, all short of the goal.
* The marker-rich plant and the repeated-symbol rival both admit large savings. With K=n, zero allowances, the former has constructive costs of 1,938 for 3,214 positions and 7,190 for 11,765. The latter has exact optima 1,971 for 3,942 and 7,290 for 14,580. Optimization did not receive the planted maps or optima. No certificate contradicted a feasible construction.

All 48 comparisons give price-one and optimized U/N and N/U intervals, both penalties, both budgets, all controls and resource counts. Decimal limits round outward. [Summary checker](../tools/fragment_scale_report.py) verifies the eight digests, exact inequalities, denominators and all cells without running the solver. The constructive upper bound uses the [deterministic greedy tiler](../tools/fragment_price_scale.py) on the invented output alone. Ordered cut-length digests are stored for both budgets. Each verified no-fault witness remains feasible under every larger allowance.

Frozen ddcc5bf949. Eight complete process seals, 23.33 CPU seconds total, of which about 5.61 for search and tiling and 16.50 for checks, maximum process peak 35,667,968 bytes. No faults, retries, tuning or unresolved execution. No claim of optimal prices. The limit concerns the observed output length under specified cuts. It neither identifies letter values nor estimates error rates, corrected length, historical compression or any manuscript statistic. The separate pending methods review remains unchanged.
