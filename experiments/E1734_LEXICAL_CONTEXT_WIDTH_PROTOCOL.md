# E1734 — Does earlier word identity predict width beyond earlier word shape?

## Bounded decision

1. Select a conditional context comparison. E1732 finds too
   little doubling after an earlier singleton for high-rate
   optional-width laws at a fixed scaffold. E1710 tests local
   edge signs and E1727 tests matched earlier typed donors,
   both unresolved. E1536 finds predictive information in
   other lines without isolating this spelling choice. Here
   test whether an earlier word's literal identity adds
   information beyond its geometry. A shape or layout cue
   can help GEOM without giving WORD a further advantage.
2. Park further tail envelopes after E1733. They cannot test
   word-identity information in the remaining alternatives.
3. Park new source, protected and physical access.

## Source, conditioning and forecasts

One exact derived E008 TRAIN pass per phase. SHA history UNKNOWN,
reconciled with E008, E1536, E1703, E1710, E1727 and E1732–33.
Keep both strict EVA views separate. The forecast supplies one
internal i run, either length one or two, the exact surrounding
scaffold and line role. It withholds which of the two lengths
occurred. Actual first words stay omitted. The context is the
first retained word of the second preceding retained line on
the same page, with no target line or future context. Exclude
missing context or a donor within one edit of either target form.
Use all remaining eligible targets, without conditioning on
their observed binary label for that selection.

BASE uses E1727's group-balanced role/scaffold Bernoulli rule,
refitted on the binary cohort in other physical folds. GEOM
adds a regularized log-odds offset from the earlier word's exact
length, outer signs and i/e presence. WORD adds an offset for
the exact donor spelling after GEOM. Fit offsets with group-
balanced logistic loss and penalty 2 on half the squared shift,
bounded to ±log(4). Geometry and word offsets both require
three fitting groups and both labels. Unavailable offsets
are zero. While fitting offsets, supply baseline probabilities
cross-fitted within the outer training sample. Fit no model
with any target physical group. Retain fitting supports and
score exact normalized binary probabilities for each rival.

## Decision

Require 250 targets in 20 groups and 80 targets in 12 groups
with an available exact donor effect per view. Use 2,000 paired
equal-group resamples. `LEXICAL_CUE` requires WORD over GEOM
and BASE by more than .01 bits with positive lower endpoints
in both views. `GEOMETRY_SUFFICIENT` needs GEOM over BASE by
more than .01 with positive lower endpoints, and the entire
WORD minus GEOM range within ±.01 in both views. Otherwise
unresolved or unassessable. Report all absolute prevalence
and Brier checks and supported subgroup diagnostics without
rescue. This is a conditional forecast with the donor supplied,
not a generated text, meaning inference or historical unit.

Qualify group holdout, residual fit, causal donor selection,
same-geometry lexical and missing-context invented controls,
full-size replay and audit. Expected under a minute per phase.
Hard 120 s, 512 MiB, 16 MiB result and 4 MiB progress. No raw,
image, protected, outside, earlier outcome payload or native
retry. Preserve original failures and retire unused passes.
