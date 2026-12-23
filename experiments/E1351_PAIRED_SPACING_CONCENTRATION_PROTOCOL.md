# E1351 — Repeat concentration under two readings of uncertain spaces

4 November 2026. Cycle 56 block 1. Freeze before new input passes.

E1350 found excess concentration in both Voynich readings under
a length-matched physical-group reference. E188 tested separate
cohorts with several spacing policies. E1168 and E1254 tested
position and context switching on paired uncertain-gap material.
Use the exact 525 paired E1152 lines and their 686 original
exclusions to ask whether the concentration excess depends on
whether the same uncertain gaps are split or joined.

Reproduce E1168's exact paired projection, including unspaced
glyph identity, source indices and group and fold membership.
Keep complete lines because their first word can change with the
policy. Preserve exact codepoint length and first, interior or
last role at every slot. A singleton keeps its own role and
supplies no within-line pair. No policy is taken as physical truth.

For every same-length unordered pair on a line, compare observed
exact equality with the expectation under group-level word
reallocation. The reference pools words separately by exact length
and role in each policy. For a pair of the same role, the probability
is the exact match chance without replacement. For different roles,
use the dot product of the two role-specific word frequencies.
The target line contributes to the group pool. No original text
is supplied to a production model.

Match both policies across cells of exact length, unordered role
pair, line size 2–3, 4–6 or at least 7, and reference probability
below .01, .01 to below .05, .05 to below .15, or at least .15.
Require five pairs per policy per cell, at least five common cells,
150 matched pairs and 15 groups per policy. Withhold effects if
either gate fails. Retain all counts and exclusions.

Score observed minus expected per pair with equal common-cell
weights. Use 2,000 paired whole-group resamples, seed 1351000,
renormalizing the fixed weights per draw. Report both policy
residuals and split minus join. Positive concentration requires
mean >.005 and positive lower bound. Practical equivalence
requires the entire difference range inside ±.005. A policy
difference requires absolute mean >.005 and a signed range. Report
whether both are positive, whether magnitude is equivalent or
different, and otherwise unresolved. The policies are related
readings of the same selected lines. This is an ambiguity check,
not a new independent corpus or a historical explanation.

One literal SHA history lookup returned unknown within coverage.
Reconcile with E1152, E1168 and E1254. One checksum-verified
E1152 derived TRAIN frame pass per phase. Original source passes
remain closed. No raw, protected, image, historical or external
source. Verify identities, role-preserving reference by enumeration,
common support and paired group resampling. Local CPU, expected
under 30 seconds per phase, caps 300 seconds and 16 MiB. Preserve
original failures and retire unused passes. Save numeric aggregates
and unchanged exclusion identities, without source spellings.
