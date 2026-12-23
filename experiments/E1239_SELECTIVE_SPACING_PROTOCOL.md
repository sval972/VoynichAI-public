# E1239 proposal — Compare cross-direction agreement at matched coverage

Cycle 34 block 1. See the
[decision packet](20261104_CYCLE34_SELECTIVE_SPACING_DECISION.md).
Freeze code, checks and exact archives before input access.

Retain all E1238 rows. An agreement selection requires unique
forward and reverse original-fit predictions with identical
complete cuts in recorded coordinates. For each physical group,
each single-fit control selects the same number of unique
predictions by its own highest log posterior. Round the
ranking scores to ten decimal places in bits and break ties
by ascending original source index. Compare exact recorded
mask correctness using the selected model's own prediction.
Keep all non-selected lines and all group dispositions.
Compute pooled and equal-group coverage. Groups with zero
accepted lines contribute to coverage but not precision.

Require at least 25 groups with any agreement and 15 groups
with a selection difference from at least one individual
ranking in each witness. Otherwise UNASSESSABLE_SELECTION.
For AGREE_IMPROVES require both witnesses' paired agreement
precision gains over both controls above .02, with all four
lower bounds above zero. If both gains in both witnesses
are within ±.02 by paired intervals, classify EQUIVALENT.
Otherwise UNRESOLVED. Independently report whether each
witness clears .25 pooled coverage and .65 agreement precision
with a lower bound above .60. This is a practical benchmark
for recorded spacing candidates. Use equal-group precision,
2,000 paired draws, seeds 1239000 and 1239001.

Use one pass each on phase-matched sealed numeric E1238 outputs
only. No source-frame, raw, image, protected or external input.
Verify line and group identities, complete cut coordinate order,
tied dispositions and correctness, but selection may use only
prediction fields and identities. Qualify equal coverage,
selection independence from targets and handling of ties and
empty groups. Start the auditor only after producer completion.
Keep original partials and retire unused passes without retry.

E1238 receipts identify every exact archive and its adaptive
TRAIN exposure. The new scope consists only of two producer
and two auditor numeric passes. Forecast under 20 seconds
and 16 MiB output per phase, with caps of 120 seconds and 32 MiB.
