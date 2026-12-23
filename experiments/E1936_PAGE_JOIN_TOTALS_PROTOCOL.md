# E1936 - Are page join counts sufficient without their slot assignments?

## Decision

With the actual half stocks and exact midpoint signs at
each slot, E1932 and E1935 leave native cross-line exact
and one-substitution recurrence within their frozen
tolerances. Exact midpoint assignment can itself give
the model substantial information. Keep the same half
stocks, widths, line roles and position of one fixed half.
Compare a free exchange with one that keeps only page
join totals. The latter preserves all within-word bigram
counts on the page in each width and role. Both can move
the missing-side join signs between slots. This tests
which information the two observed rates require under
these exact laws. E1928 preserves another recruitment
of joining signs during off-fold forecasts. E1915
supplies the more detailed within-line unspaced trigram
inventories and does not use this word-half comparison.

## Exact source and projections

One producer and one auditor pass of the previously used
E008 strict EVA TRAIN archive, with the known literal hash
prior lookup UNKNOWN and manual E008/E1928/E1932/E1935
reconciliation. No raw, external, image, protected, other
witness or prior source pass. Keep 682/1,575 loci and
43/45 original groups, and exact E1932 and E1935 targets.

Use the floor-width midpoint and freeze one half at every
slot. Work separately on each literal page, width and
first/interior/last role. A one-sign word stays unchanged.
STOCK uniformly permutes the other fragment within that
page's width/role cell. BRIDGE_COUNTS first partitions
slots by fixed-side boundary sign. Within each partition,
assign the observed number of labels for each moving-side
boundary sign uniformly. After assigning the labels, draw
a uniform permutation of moving fragments within each
page/width/role/moving-side boundary-sign stock. This
preserves actual join-pair counts in each cell. Different
cells and label strata are independent at their specified
stages. It does not preserve other conditional patterns
of a fragment given the fixed half or line.

Compute expectations exactly. For two slots, their moving
boundary labels are sampled without replacement in the same
fixed-side stratum and independently in distinct strata.
Given the two labels, the fragments are then sampled without
replacement from the same fragment pool and independently
across different pools. Audit the two levels against complete
enumeration at invented sizes. Use both head-fixed and
tail-fixed orientations. Maintain separate slot and source
identities. No per-slot target labels or whole-form
inventory is given after the projection.

## Frozen support and comparison

Require >=200 slots across >=25 physical groups in each
witness for each orientation where the fixed boundary-sign
stratum has at least two different moving-side labels and
the stratum occurs on at least two lines. This support gate
uses geometry and labels only. Do not restrict the outcome
denominators to variable sites. Count cross-line exact
matches per thousand all-width opportunities and cross-line
Hamming-one pairs per thousand equal-width opportunities in
the same literal page, with equal physical-group weights.
Both observed counts, roster and page identity must
reconcile with E1932 and E1935. Keep all pages including
ones with no variation.

For each law require both outcomes and orientations to
match their respective rate tolerances in both views.
Use ±1 for exact and ±5 for near repeats, all points,
deletions and intervals. Report observed minus expected
with 2,000 fixed paired resamples, seed 1936000 plus 100
per witness (ZL then IT), ten per endpoint, two per law
and orientation index. Call a law inadequate on an
endpoint only with the same directional excess or deficit
above the tolerance at point and all deletions, and a
signed interval, in both views and both orientations.
Report full numerical outcomes even if the qualitative
decisions are open. A successful coarse control bears
on conditional rates only. Neither identifies a physical
orthography, copying history or linguistic meaning.

## Qualification and limits

Check identical half and role totals, exact join total
preservation in a finite enumerator, distinguishable
invented controls, independent rational pair accounting,
and both full invented phases. Expected under one minute
per phase on local CPU. Hard 300 seconds, 512 MiB and
4 MiB per phase. Checkpoint support and every group.
Preserve any failures and close unused passes. No retry.
