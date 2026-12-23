_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2419 | Do two herbal contrasts favor the same spellings?


## Before spelling comparisons

Of 169 checked panels, 31 lack an admitted label and 30 are outside the four cells. Metadata give 79 H1, 10 P1, 8 H2 and 11 B2 sides. Hand 2 occupies gatherings 4, 5, 6 and 13. Exclude 24 H1 sides before text filtering. No remaining sheet belongs to two cells. Below, occupied sides / lines count at least one retained token, preserving every repeated occurrence. The record contains original positions, flags, shape coverage per sheet, totals including unused rows and both split labels. No cross-cell spelling match yet.

|Reading, mask|Common shapes|H1 sheets / tokens|P1|H2|B2|Occupied sides in cell order|Occupied lines|
|---|---:|---:|---:|---:|---:|---|---|
|IT local|83|16 / 1647|3 / 743|3 / 597|5 / 2718|52,9,8,11|439,110,88,436|
|ZL local|70|16 / 1377|3 / 778|3 / 502|5 / 2278|52,10,7,11|421,119,85,425|
|IT strict|79|16 / 1629|3 / 728|3 / 561|5 / 2712|52,9,8,11|434,108,83,434|
|ZL strict|31|16 / 685|3 / 244|3 / 157|5 / 1162|46,8,7,11|206,44,27,198|

All exceed 50 tokens and two occupied sheets per cell and three common shapes. Gatherings by cell are {1,2,3,7,15,17}, {15,19}, {4,5,6} and {13}. Removing 13 makes B2 empty. Removing 19 leaves one P1 sheet. Report every nonempty omission descriptively with support flags. Primary eligibility and strict screens use the full cells. All single-sheet deletions still have at least two sheets per cell.

## Fixed comparison

Normalize counts separately by sheet totals and average occupied sheets equally per cell. Within each exact length/first/last shape z, use conditional probabilities p and multiply by 1,000 times the smallest cell mass for z. No renormalization. Report excluded shape mass and extra trimming from each cell. The four similarities in order are H1·H2, H1·B2, P1·H2, P1·B2. Direct margins subtract the second and third respectively from the first. D combines the four with signs + − − +. Check equality with the sum over spellings of weighted (H1−P1)(H2−B2), all conditional. A comparison-section resemblance by itself can inflate D.

For each shape take names present at least once in either hand-2 cell. On them x = weighted hand-1 difference including the 1,000 factor and y = conditional hand-2 difference. Hand-1-only names cannot receive mass. One common name permutation moves both cells' entire profiles including all sheets. Under uniform permutations of n names the mean is Σx Σy / n. A centered y has expected squared value Σ(y−ȳ)²/n at any destination and expected cross product minus that divided by n−1 at distinct destinations, since its sum is fixed at zero. Thus variance equals the product of the two centered sums of squares divided by n−1. Singletons have variance zero. Swapping any inversion cannot lower the sum when both factors are increasing, so equal and opposite orders attain maximum and minimum. Add moments and extrema over independent blocks. Repeat restricted to equal numbers of occupied hand-2 sheets per type, counted over both cells. Count exchangeable names (block size >1), nonzero-variance blocks and their names, plus fixed contributions of singleton and all zero-variance blocks. These are conditional scales without a manuscript randomization assumption.

Recompute every mass, score and margin after deleting each sheet and each gathering separately, for each mask and view. An empty cell gives no contrast. A primary reading must have D>0, both margins >0, positive shape-only variance, D above the shape-only mean by ≥2 SD (compare squares after checking sign) and D>0 after each sheet deletion. Strict requires both positive margins and positive D where supported. No strict support gives at most a tentative lead. Require every condition in both readings for a shortlist. Only then take the top five eligible shared forms by descending minimum primary contribution with positive conditional herbal differences in both hands and both readings, literal tie order. Report sheet dependence. No rescue by diagnostics. Otherwise close with aggregate results. Neither mechanism, meaning, independent confirmation nor statistical significance follows.

## Integrity

[Production](../tools/herb_match.py) uses fractions. Save counts by shape and opaque literal-order ID. No ranking before the full pass. [Independent readback](../tools/herb_audit.py) uses common integer denominators within cells, an uncentered second moment and explicit deletion filters. [Tests](../tools/check_herb_match.py) include 819 exact blocks, whole-profile exchanges, hand-1-only words, flat profiles, disjoint shapes, a comparison-only effect, relabeling and reordering, serializing a four-shape example exactly at two SD and detecting corrupt deletions. Before freeze three mistaken fixture expectations were corrected. Equal occupancy still allowed an exchange, two aligned terms gave 1,000 instead of 500, and three independent unit contrasts gave √3 SD. No native outcome or model change.

After guard run once with `python -I -B -S tools/herb_match.py once`, then `python -I -B -S tools/herb_audit.py audit`. Require identical opportunity bytes first. The exclusive run directory marks the attempt. Hold failed outputs without retry. No review or remote transfer. Keep prior closures intact.

## Independent artificial cases fixed before generation

Use 100 independent corpora per mechanism, NumPy default_rng([20261221,2419,mechanism,index]) with zero-based indices. Match observed token totals by sheet and arm. Use the longer of the two sheets' local counts to generate a common invented sequence per sheet. Each reading takes its own count as a prefix, strict takes its own smaller prefix. These nesting and sharing assumptions are artificial. Six shapes with base probabilities proportional to 1,2,…,6 cyclically shifted by cell index in H1,P1,H2,B2 order. Eight different possible interior identities per shape, fixed hand-specific commonest ID 0 (hand 1) or 1 (hand 2) with probability .55, else uniform over all eight. Replace 40% independently with ID 2 in (1) both herbal cells or (2) both comparison cells. In (0) use the base unchanged. In (3) use only a gathering convention. All cells use ID 2 with probability .40 instead of a base draw except gatherings 19 and 13, which use ID 3 and ID 4 respectively with the same probability. In (4) start as in (1) then independently redraw 40% of identities uniformly per recording. No shape changes. Run exactly the same mathematical screens using vectorized double precision checked on inventions against the rational calculation. Report individual and joint call proportions, component gates and Wilson intervals. Include an observationally equivalent gathering versus content pair. No tuning, evaluation credit or rescue from these cases. Scope audit and external documentary search remain separate.
