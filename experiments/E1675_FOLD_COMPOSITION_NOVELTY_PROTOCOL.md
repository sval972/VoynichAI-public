_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1675 — Does physical fold composition explain the excess novelty?

## Bounded candidate decision

1. Select a direct fold-composition test. E1674's occurrence-
   and group-removal predictors outperform old spelling-mass
   forecasts but miss novelty by 48–69 per 1,000 for GROUP.
   If the actual fold arrangement concentrates similar lexical
   groups on the same side, it should make more query spellings
   novel than size-stratified random arrangements. A reference
   of similar novelty leaves the deficit to other calibration
   or vocabulary effects. E1555 matches which physical locations
   are available in two witnesses for a different innovation
   endpoint. It does not vary how groups are held out.
2. Park new style-label inputs. E1142's original metadata
   reading is closed and this question needs no such labels.
3. Park another smoothing or donor-strength change without
   measuring whether the assigned folds matter.

## Exact scope and fixed observations

Use pinned E008 strict derived TRAIN once per phase. Bounded
SHA history UNKNOWN, reconciled against E008, E1588, E1620
and E1670–74. Reproduce E1670's exact 3,047/7,704 admitted
query positions and 816/1,850 original novel occurrences.
Retain every original role, physical group and fold. Define
each spelling's availability incidence using all eligible
E1670 fitting-length occurrences in the same witness, not
only the admitted query rows. Omit actual manuscript word one.
Keep the original admitted cohort fixed in all comparisons.
This measures availability, so alternative stocks do not
trigger new query admission. No protected, raw, images,

## Matched fold reference

Use all physical groups represented in the joint eligible
witness roster. Assign four size strata by the rank of each
group's sum of eligible word occurrences across both views,
with literal group ID as tie break and stratum floor(4*rank/N)
for ranks from zero. Independently permute the original fold
labels within each stratum. This preserves fold group counts
and the small/large group composition. It approximates equal
donor budgets without forcing identical token totals. Use the
same assignment in the two related witnesses.

An occurrence is novel under an assignment exactly when every
group containing its spelling has the same assigned fold.
Its exact reference probability sums over common fold labels.
Within each size stratum, the probability that the required
distinct groups all receive a given label is the ratio of
binomial coefficients for the number of that label and the
total number in the stratum, with zero when impossible.
The across-stratum product gives the exact joint probability.
Keep observed leave-one-group-out novelty as a separate
descriptive comparison, with the same fixed queries.

## Frozen comparison

Require 1,000 admitted words, 20 groups and at least 200
occurrences whose reference novelty lies strictly between zero
and one in each view. Average per 1,000 words within physical
groups then equally across groups. Compare actual folds with
the exact randomized-fold expectation. Use 2,000 group draws
at 1675000 plus view index. Save 199 complete fold assignments
at seed 1675100 and exact upper-tail ranks. Material excess
requires both means >20 per 1,000, lower endpoints >1e-10
and zero assignments as large in both views. Small requires
both ranges within ±20. Otherwise unresolved. This is a fixed
corpus diagnostic, with no historical partition or label claim.

Qualify the binomial probability against exhaustive assignments,
both graph-incidence constructions, immutable query membership,
full-size owned gzip and complete retention. Expected under 45 s
per phase. Hard caps 180 s, 512 MiB, 16 MiB final and 4 MiB
progress. No retry or scope expansion.
