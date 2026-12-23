# E1349 — Does excess repeat concentration persist across disjoint sets of lines?

4 November 2026. Cycle 55 block 4. Freeze before new TRAIN passes.

E1347 found an inventory deficit beyond the group word pool in two
complete generators. E1348 missed group-weighted pair calibration.
E188 tested line concentration relative to native page pools.
E1142/E1155 tested spelling or length profile persistence. Here the
target is residual exact-word concentration after accounting for
the words and slot types available in each half of a physical group.
A persistent group-level tendency should make a separate half
predictive. A line-specific tendency with no group component should
favor the off-fold population reference over a noisy same-group cue.

Use both sealed E1165 TRAIN frames and omit the first word. For each
group use eight fixed balanced partitions. For partition number 0–7,
order whole lines by SHA256 of the ASCII string partition/group/source
index, using slash separators and the source index as tie breaker.
Alternate the sorted lines between halves. Each half must have five
lines and 30 within-line same-length unordered pair opportunities.
Require four admissible partitions per group. All groups and exclusion
identities are retained. Partitions share lines across repetitions
of the split and are not independent samples.

The outcome is actual exact matches within lines minus the expectation
under word reallocation within the half, per 1,000 same-length pairs.
The reallocation keeps each slot length and whether it is the line's
last word. For two internal slots of one length use the match chance
for two draws without replacement from that pool. For an internal
and final slot use the dot product of the two pool frequencies.
There is no pair of final slots on one line. Each half uses its own
vocabulary. No words are shared between training and target halves
within a partition, though spellings can recur.

Fit the nonpersistent forecast as the mean of eligible group means
from other physical-group folds. Use two fixed group-size strata,
10–19 admitted lines and at least 20. Require five fitting groups
in the stratum. The persistent forecast adds the donor half's
deviation from that mean, shrunk by n/(n+100), where n is the donor
half's pair count. Forecast in both directions, using the identical
baseline, and average over all admitted directions and partitions
within each physical group. The target half vocabulary enters only
the outcome adjustment. This is conditional prediction of a
numeric residual and no chronology is assumed.

Require 15 scored groups per reading. Use 2,000 physical-group
resamples, seeds 1349000/1349001, with equal group weights. The
primary gain is nonpersistent squared error minus persistent
squared error, in squared repeats per 1,000 pairs. Persistence
requires mean gain above 25 and positive lower bounds in both
readings. Both means below −25 with negative upper bounds favor
the nonpersistent rule. Otherwise unresolved. Report the mean
cross-product of the two deviations from baseline as a secondary
diagnostic. It cannot rescue a failed score. Neither direction
identifies a physical production cause or language.

Two literal SHA histories returned unknown within index coverage.
Reconcile with E1165, E1347 and E1348. One checksum-verified pass
per TRAIN frame per phase. No raw, protected, image, historical,
external or generated checkpoint input. Verify exact expectation,
hash splits, fold isolation, and resampling. Local CPU, expected
under 30 seconds per phase, caps 300 seconds and 16 MiB. Preserve
failures and retire unused passes. No split or threshold rescue.
