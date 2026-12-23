_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can neighboring lines be distinguished by corresponding positions?

21 December 2026 · **Enough recorded positions for a proposal. Copying is unidentifiable from this comparison alone.** A common positional convention cancels in expectation under exchangeable partners. Gradual changes within a page can leave a positive difference. Two independently written lines using one local template can have exactly the same joint law as direct copying. This preparation used lengths and order only for the manuscript. All character comparisons below use inventions.


## What survives

After the 74-group check, the counter verified ownership, split, addresses, class and width accounting against E2414's order metadata and E2420's opportunity file. IT and ZL are separate. The saved serial advances by one only for consecutive recorded loci. We also require consecutive address numbers, compatible placement, zone and transcriber and consistent recorded boundaries. Either a verified paragraph break or an inside join is consecutive. This inherits the [record order assumptions](../experiments/PARAGRAPH_DISTANCE_OPPORTUNITY.md). It cannot establish physical adjacency.

E2420 exclusions in IT/ZL were interruptions 370/371, locator 36/36, short row 28/29, annotation 0/26, other quality 32/573 and otherwise eligible under 15 signs 21/20. All admitted IT lines are strict. ZL has 1,081 strict and 843 with the original uncertain-space exception. The only use of recorded segment widths was to get unspaced lengths and check the record identity. No spelling, movable-word flag, earlier match result, raw record, image or historical source used.

|Step|IT|ZL|
|---|---:|---:|
|Original ordinary rows|2,978|2,979|
|E2420 complete lines|2,491|1,924|
|Runs / unpaired tails|243 / 157|564 / 344|
|Consecutive pairs before width check|1,167|790|
|Loss if either length below 24|141|101|
|Loss if only one pair on that side and class|16|27|
|Retained pairs / movable sets / sides|1,010 / 105 / 104|662 / 85 / 84|
|Sheets / gatherings|43 / 16|39 / 15|
|Minimum line length per set, range|24–88|24–54|
|Second shorter / equal / longer|513 / 102 / 395|334 / 45 / 283|
|Mean / maximum absolute difference|7.10 / 41|7.78 / 41|
|Line positions beyond set minimum, both lines summed|40,237|24,651|

Pair from the start of each uninterrupted run, discard a short pair together and leave later partners fixed. Only the other-partner calculation can combine separate runs on the same side and in the same P class. In IT, 228 runs begin on a new side or after an exclusion, 13 after a gap and two after a placement failure. In ZL these counts are 558, four and two. Counting eligible predecessors backward independently reconstructed the exact pairs. Both views exceed 100 pairs and 15 sheets.

|View and exposure|Pairs|Sets|Sheets|Gatherings|Original ordinals|Other-partner ordinals|
|---|---:|---:|---:|---:|---:|---:|
|IT TRAIN|642|67|30|16|13,488|194,488|
|IT released VAL|368|38|22|11|7,493|108,474|
|IT total|1,010|105|43|16|20,981|302,962|
|ZL TRAIN|414|54|29|15|9,270|98,080|
|ZL released VAL|248|31|17|9|5,144|56,054|
|ZL total|662|85|39|15|14,414|154,134|

Sheets and gatherings overlap across splits. The largest sheet contributes 96 IT or 64 ZL pairs. Both readings retain the same ordered row addresses and class for 360 pairs in 76 sets on 36 sheets, with 7,286 common in-range ordinals. Set minima coincide for 252 of those pairs. Shared indices do not establish corresponding signs or independent replication.

## What moves

For m pairs on one side and class, shorten all lines to the common minimum L. For first line i and second line j, let Hᵢⱼ be the rate of equality at indices 4 through L−5 inclusive, minus the average rate using the second line displaced one index each way. Every comparison has L−8 opportunities. Give i its Hᵢᵢ minus the mean of the m−1 other entries in its row. Average these differences by pair within sheet then equally over sheets. Whole-line lengths beyond L confer no extra weight.

* Of m! labeled assignments, m!−1 change something. Exactly k partners change in C(m,k) Dₖ orders, where Dₖ = k! Σ from j=0 through k of (−1)ʲ/j!. This chooses the moved indices then forbids fixed points on them. A specified partner moves in (m−1)(m−1)! orders. Moving all requires Dₘ. Sizes range from 2 to 25 in IT and 2 to 18 in ZL. For the 14 IT and 24 ZL sets of size two only one fully changed order exists.
* Multiply across sets to count joint orders. All assignments total about 3.6193 × 10^784 and 6.1716 × 10^451. Subtract one to remove the joint identity. Requiring some change in every set gives about 4.1525 × 10^778 and 2.9827 × 10^443. Moving every partner gives about 1.4341 × 10^740 and 4.1113 × 10^417. These are address counts. Identical signs or templates can make distinct orders score identically.
* A uniform derangement gives each other partner equal probability by symmetry. Thus the off-diagonal mean is exact without sampling. A uniform unrestricted order leaves one fixed partner on average and includes the diagonal with weight 1/m per row. Under exchangeability of the second lines conditional on the first lines and eligible set, every row's assigned and remaining means have the same expectation. The contrast has mean zero. For a given assignment its contrast equals m/(m−1) times its assigned mean minus the grand mean scaled by that same factor.
* Only 15,302 IT and 7,402 ZL other-partner edges exist. Each line participates in m comparisons including its own. One assigned second line removes a choice for all others. Adjacent displaced indices also share signs. Neither orders nor individual indices provide independent samples. Sheets can still share gathering conventions.

## Artificial sensitivity and specificity

The generator used only the retained length and order layout. Eight symbols, one preferred by index with a 40% chance and uniform otherwise. Independent seeds for each view, law and repetition, 20 runs each. Values below are percentage points of agreement above adjacent offsets. SD is variation across draws. The last column counts how often the planted draw exceeded this rival over all 400 combinations. Signed and absolute comparisons gave identical counts with zero ties. These reuse draws.

|Layout / law|Original|Others|Difference ± SD|Range|Positive|Copy greater|
|---|---:|---:|---:|---:|---:|---:|
|IT stationary|16.05|16.14|−0.09 ± 0.42|−0.84 to 0.55|9/20|400|
|IT drift|10.73|7.78|2.95 ± 0.69|1.13 to 3.96|20/20|400|
|IT shared template|23.21|15.84|7.37 ± 0.51|6.50 to 8.52|20/20|266|
|IT 10% copy|23.55|15.90|7.65 ± 0.50|6.64 to 8.46|20/20|—|
|ZL stationary|15.84|16.08|−0.24 ± 0.56|−1.04 to 0.96|9/20|400|
|ZL drift|10.40|7.89|2.51 ± 0.78|0.98 to 3.84|20/20|400|
|ZL shared template|23.44|16.12|7.32 ± 0.74|6.31 to 8.67|20/20|202|
|ZL 10% copy|23.21|15.93|7.28 ± 0.79|5.56 to 8.59|20/20|—|

Stationary same-index agreement is .265, versus .105 on adjacent offsets. Both partner choices receive that .16 excess. During drift the preferred symbol moves gradually to a different inventory with probability equal to fractional page rank. At ranks u,v expected H is .16[(1−u)(1−v)+uv]. Its original-minus-other average equals .32 times the sample covariance of first and second ranks within the set. The ranks increase together. The exact sheet-weighted expectations are +2.918 and +2.773 points. A positive sign alone cannot distinguish this from a local link. The observed magnitude separation applies only to these fixed examples.

**Exact counterexample.** At one index let p be the position law. Direct 10% copying gives joint mass .9 p(x)p(y) + .1 p(x) 1{x=y}. Instead draw a hidden template sign from p. Each line independently follows it with probability √.1, and otherwise draws afresh from p. Both follow it with probability .1. In every other case the signs have independent law p. This gives exactly the same mass for each pair of signs. Independent templates across indices and pairs, and ordinary marginal draws in unequal tails, extend equality to the full observed lines. Both mechanisms therefore add .1(1−.265) = .0735 to the expected contrast. Even an arbitrarily large sample cannot distinguish them here. The apparent 266/400 advantage on one layout is finite-draw variation.


## Verification and restart

Frozen plan and counter f6e4c3b74a, metadata and [generator](../tools/ordinal_preflight_inventions.py) 1c3504c9f0. Checked 6,561 length/admission patterns plus continuity failures. Exhaustive permutations at sizes 2–7 include shared starts and unequal tails. A direct matrix verified the fast count on the first draw of every case. The [separate audit](../tools/ordinal_preflight_audit.py) checks the joint law with rational arithmetic, drift expectations, order formulas and saved summaries. Per-view law files alongside the summary contain original, other, difference and expectation for seeds 0–19.

Preparation complete. Readback only from project root, stopping on any failure.

    python -I -B tools/check_development_groups_20261220.py
    python -I -B -S tools/ordinal_preflight.py check
    python -I -B -S tools/ordinal_preflight_inventions.py check
    python -I -B -S tools/ordinal_preflight_audit.py

