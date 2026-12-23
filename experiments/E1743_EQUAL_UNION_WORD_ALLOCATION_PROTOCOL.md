# E1743 — Exact spelling at common donor-union probability

## Bounded decision

Select the exact allocation question preselected in
20261107_POST_E1742_TRAIN_PRESELECTION.md. E1741 held donor counts
and union mass equal between the two donor models. Its comparison
with BASE still mixed exact allocation with the chance of seeing any
donor spelling. Give all models the same union mass, then compare
where they put it. Also compare a single calibration with separate
familiar and unfamiliar calibrations. Park new protected transport,
generation and further source access for this block.

## Source and fitting

Exact E008 TRAIN only, one derived archive pass per phase. SHA history
UNKNOWN within index coverage. Manual reconciliation with E008,
E1719, E1740 and E1741 finds this same TRAIN role and exact archive.
Respect E005 physical-group folds and inherited complete-word
projection. Witnesses separate. No reused-page outcome or protected
input. Whole target line withheld from both pools. Use E1741 matching
and donor selection exactly, including role, i class, off-fit
familiarity, .10 mixing and the 64-per-cell cap.

For each outer fold f, score pseudo-targets on the other four folds.
For pseudo-target fold j, rebuild the whole E1740 fit excluding both f
and j. The calibration uses matched contexts entirely inside each
pseudo-target physical group. Cache each unordered pair's fit for
its two directions. Learn a logistic offset relative to the E1741
matched mixture's conditional union probability. Minimize the sum
of equal-weight physical-group mean binary log losses in natural
units plus .5 times the squared offset divided by two. Bound the
offset to ±ln(20). Estimate one common offset and two offsets for the
predeclared familiarity split. Structural zeros and ones stay exact
and carry no offset information. An absent fitting panel has zero
offset. Refit E1740 for each outer target fold with only that fold
excluded. No scored target enters its fit or calibration.

For each active role/class/familiarity cell, multiply the full
probability of a spelling by new union mass / old union mass inside
the union and new complement / old complement outside. This
preserves within-part ratios, complete normalization, role, class
and familiarity masses. A missing donor cell is unchanged.
The target's observed class, familiarity and union membership are
used to evaluate its mass under the complete law. None is supplied
as evidence to forecast it. PAGE and COMPANION must retain their
log score difference. All three must agree outside the union.

## Decisions and limits

Equal physical-group weighting, 2,000 paired resamples. Whole-word
comparison on E1741 COMPARABLE requires at least 500 words in 20
groups and 200 union hits in 15 groups per witness. PAGE allocation
requires >.02 bits and positive lower endpoint against both BASE
and COMPANION in both views under both shared and split calibration.
Report union-hit and unfamiliar diagnostics separately. A split
membership win requires >.01 bits and positive lower endpoint for
split over shared binary membership in both views, with at least
200 informative active words in 15 groups for each familiarity
panel per witness. Endpoint numerical guard 1e−10. No outcome
rescued by other panels. Equal conditional masses are a test of
local predictive allocation, with no direction or causal claim.

Qualify finite exact mass, deterministic cells, physical-fold
exclusion, full invented dimensions and independently checked
audit. Expected under two minutes per phase, hard 240 s/512 MiB,
16 MiB output and 4 MiB progress. Preserve original partials
and close remaining passes on failure. No raw transcription,
image, VAL, FINAL, provider TEST, external access or retry.
