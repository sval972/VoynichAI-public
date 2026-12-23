# Is the shared-rank contradiction on physically matched text?

17 December 2026 • **No positive count is certified for independently matched spans.** Existing checks align recorded strings. They do not bound how often removing each reading's first word leaves a different underlying span. This audit uses reports, protocols, code, the anonymous [E2307 summary](../results/E2307/producer_summary.json) verified against its published digest and [released arithmetic](SHARED_PARITY_COROLLARY.md) only. No rows, certificates, address comparisons, joins or new measurements.

## Which units were compared

* [E2261](../experiments/E2261_FSG_DICTIONARY_PROTOCOL.md) takes regular 3–64-word TRAIN prose, strict ASCII letters/digits with case preserved, excluding irregular records and uncertain divisions. [E2234](../experiments/E2234_INTERNAL_TEMPLATE_IDENTITY_PROTOCOL.md) and [E2235](../experiments/E2235_PRODUCTIVE_PROFILE_HURDLE_PROTOCOL.md) preserve the separate strict EVA stock, 682 ZL and 1,575 IT records, 17,676 words combined. Each source already dropped its own initial word. [E2262](E2262_FSG_LOCAL_CODE_REPORT.md) selected one conflict from the 647-way three-reading alignment plus two nearby controls. The nonempty directional test failed even after joining. The selected line was expressly masked before the later comparisons. Its frequency cannot be extrapolated.
* [E2288](../experiments/E2288_UNANCHORED_READING_CODE.md) and [E2289](../experiments/E2289_READING_PARITY_BOUND.md) use the same [strict projection](../src/statistics/unanchored_reading_code.py), matching TRAIN group, page and locus separately for FSG with IT and ZL. E2288 estimates a conversion on equal-count word ranks in other folds. Its doubly unfamiliar word counts (1,263 IT, 544 ZL) and unequal-line edit averages are not counts of identical spans. E2289 takes *all* those shared retained tails for parity, independent of conversion availability, and the disjoint equal and unequal count strata. [E2290](E2290_READING_POSITION_INTERVENTION_REPORT.md) further requires all three counts equal and a single known A/B style across sources. Its [roster](../src/statistics/reading_position_intervention.py) has 459 lines and 3,205 candidate ranks before sign, length and training-support cuts. These 459 are a subset of each EQUAL universe.
* [E2307](E2307_TRANSCRIPTION_CUT_ALIGNMENT_REPORT.md) uses those same pairwise strict tails, other-fold sign conversions and minimum unit character edits. At least two retained words per side, every needed sign mapped and each rendered word nonempty are required. [Code](../src/statistics/transcription_cut_alignment.py) and [driver](../tools/run_cut_alignment.py) distinguish cut placements on all optima from the existence of one optimum matching all same-rank boundaries. The latter is exactly zero extra cost for imposing every paired boundary. On unequal counts this statistic is undefined. Zero joined edit cost is another test.
* [E2308](E2308_UNSPACED_COUNT_CODE_REPORT.md) and [E2309](E2309_DISJOINT_PAGE_CODES_REPORT.md) compare transferred multisets and spellings on E2288's 1,263/544 unfamiliar word occurrences. Replacing corresponding lines by disjoint same-page halves degrades transfer. That demonstrates shared information without validating each endpoint.
* [E2310](E2310_CORROBORATED_CLOCK_INTERVALS_REPORT.md) has 1,460 IT, 648 ZL and 646 triple-shared lines **before** internal placement. The [matcher](../src/statistics/corroborated_clock_intervals.py) requires both cuts uniquely placed on optimal paths and an exact converted internal word. It deliberately excludes both retained edge words. Matched-run gaps are 3,130/10,163, 1,359/4,122 and 1,293/4,101 respectively. [E2311](E2311_DIVIDER_MEMORY_REPORT.md) additionally requires [nonempty individual renderings](../src/statistics/divider_memory.py) on common words (7,115 eligible sites, 1,292 actual cuts per direction). [E2312](E2312_ENCLOSED_PARTITIONS_REPORT.md) examines [one to four enclosed words](../src/statistics/enclosed_partitions.py), length 4–24 in each recording. Its 14 conflicting recurrent inputs among 234 and [E2313](E2313_PARTITION_CONTEXT_REPORT.md)'s 31 assignment pairs concern partitions inside stretches, not counts of complete matched line tails.

| FSG paired with | Universe | Usable / unmapped | Joined zero edits | One optimum with all rank cuts | Forced onto cuts / source cuts |
|---|---:|---:|---:|---:|---:|
| IT equal |1057|638 / 419|347|611|4110 / 4153|
| IT unequal |403|259 / 144|81|—|1725 / 1907|
| ZL equal |490|323 / 167|171|318|1907 / 1918|
| ZL unequal |158|110 / 48|44|—|709 / 801|

From totals alone 320–347 IT and 166–171 ZL equal-count lines have both zero edits and a simultaneous optimum. At least 595, 77, 312 and 18 usable lines respectively have every FSG cut forced onto some target cut (at most one further affected line per nonforced cut). No guarantee of one-to-one cuts. No independent span certificate follows even with all criteria together. For example the identical physical string split as a|zbc|de versus az|bc|de yields different retained spans. A conversion deleting z gives perfect agreement on the remaining words, counts and cuts. Conversely ab|c|d versus a|b|c|d can cover exactly the same retained span.

## How much independent evidence would be enough?

In N rows where every proposed map misses ≥F, any specified s rows must include ≥max(0,F+s−N) misses. This is sharp given just these sizes. Put as many of F as possible outside, then the rest inside. The upper count is s, not min(F,s), because there can be more than F misses. This allocation is a counting possibility, not a fitted map. Requiring physical coincidence for all s therefore forces a first contradiction at N−F+1 if F>0. If sizes are known by stratum take the larger of the ALL floor after removing unverified rows and the sum of the two separately adjusted stratum floors. No double counting.

Minimum independently verified **whole pairs of tails**, with no further localization of errors, using each panel's strongest reported count (ALL includes the disjoint-strata improvement). “Local” grants private maps per physical group. A dash means even full verification has no positive floor from those counts.

| Panel | Maps | 20 | 22 | 24 | 26 | 30 |
|---|---|---:|---:|---:|---:|---:|
| IT all | common |991|1063|1135|1207|1349|
| | local |1145|1206|1264|1319|1418|
| IT equal | common |775|827|879|931|1022|
| | local |891|933|969|997|1038|
| IT unequal | common |242|262|282|302|342|
| | local |356|368|376|383|395|
| ZL all | common |474|506|538|570|622|
| | local |546|566|586|605|633|
| ZL equal | common |386|410|434|458|488|
| | local |442|461|478|485|490|
| ZL unequal | common |95|103|111|119|135|
| | local |—|—|—|—|—|

At all five K even every zero-edit line, or every equal-count line with a simultaneous optimum, can be spared by the count bounds separately. But among **all usable unequal-count** lines there must be ≥18 IT and ≥16 ZL common-map misses at 20, ≥8 ZL at 22. Among E2290's 459 lines, ZL equal forces ≥74,50,26,2,0 common or ≥18,0,0,0,0 local misses. IT forces none there by these totals. The 646 triple-shared lines lose at most two from the ZL ALL bounds, retaining ≥173,141,109,77,25 common or ≥101,81,61,42,14 local. These are failures within recorded selections. None establishes physical coincidence. Without that independent check every required failure could still be attributed to span differences.

[Reproduction](../tools/span_limits_invented.py) uses only published totals and tests all allocations through N=7, plus adversarial boundaries. No access changes. An independent same-start and same-end certificate on enough of a fixed cohort, or a valid upper bound below F on all mismatches, would break this explanation within the specified model.
