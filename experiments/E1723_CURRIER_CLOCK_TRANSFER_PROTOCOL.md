# E1723 — Does the within-width clock advantage transfer across Currier groups?

## Bounded decision

1. Select a cross-cohort test of internal-i duration. E1722
   finds a spelling gain after exact length is supplied.
   E1317 shows that Currier annotations account for much of a
   different spelling-profile gain. E1401 finds no joint
   annotation gain for word-length composition at fixed line
   size. A clock shared across cohorts should transfer when
   trained on the opposite category. A duration law tied to
   the annotation should favor the same category at matched
   length, even though every other spelling component is shared.
2. Park further within-word duration factor variants and the
   E1720/E1721 q branch. Neither changes this uncertainty.
3. Park new source and protected access. The existing exact
   TRAIN-only annotation frame supplies the distinction.

## Source and comparison

One exact E1142 derived annotation frame and one E008 derived
TRAIN archive pass per phase, four passes total. History lookups
return UNKNOWN, reconciled with E008, E1142, E1317, E1401 and
E1719–22. No underlying E007 records or other payload. Join
unique witness/locus and exact page, physical group and fold.
Retain each frame source index, and only use unanimous recorded
A or B at the physical group level. No new annotation, repair,
majority vote or transfer of labels between transcriptions.

All laws use the same full off-fold E1719 class, scaffold,
familiarity and earlier-page copy fits. Only the CLOCK duration
fit differs. Restrict clock fitting to unanimous A/B groups.
Each group contributes one normalized duration histogram.
COMMON gives equal weight to the average A and B histograms.
OWN uses the average from the target's category. OTHER uses
the other average. All three use the same fixed clock grid.
CAL_BASE is the unchanged stationary spelling law. Unknown
or mixed groups retain COMMON and BASE scores and have no
annotation-dependent forecast. Hold every target group and
its physical fold out of all fits.

Use E1722's exact width marginal and complete log probability.
All laws charge class, familiarity, width and word spelling,
with their own exact known stock normalization and common
copy. Primary spelling scores are conditional on exact width,
so they receive that width. The complete and width forecasts
do not receive it. Report all three and all group dispositions.
No known-class, familiar-only or pooled result can rescue the
primary decision.

## Support and decisions

In each witness and A/B category require 100 internal-i words
in eight groups overall and at least 50 such words in five
groups across three fitting folds per outer fit. Require 500
known-label words in 20 groups in each witness. Retain an
unassessable outcome if a support gate fails. Use paired
equal-group 2,000-resample intervals, preserving category
sizes in the combined panel.

`COHORT_SPECIFIC_CLOCK` requires OWN to beat COMMON and OTHER
by more than .01 conditional bits per word with positive lower
endpoints in both known-label views. `TRANSFERABLE_CLOCK`
requires COMMON and OTHER to beat BASE by more than .03 with
positive lower endpoints in both combined views, positive
OTHER lower endpoints in both separate categories and views,
and OWN minus COMMON intervals wholly within ±.01 in both
combined views. Other supported results are unresolved. The
fit can reflect annotation, writer, section and collection
composition. It cannot identify a historical cause or language.

Qualify both source projections and complete scoring on
invented data, including missing and reversed labels, unequal
cohort sizes, same-width normalization and all outcomes.
Expected under one minute per phase. Hard 120 s, 512 MiB,
16 MiB output and 4 MiB progress. Preserve original failures
and retire remaining passes. No raw, images, protected, outside
data or retry.
