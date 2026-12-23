# E1238 proposal — Recover all breaks without a supplied first word or count

Cycle 33 block 6. See
[the decision packet](20261104_CYCLE33_COMPLETE_MAP_DECISION.md).
This proposal and its invented checks open no payload.

Use the four exact E1236 fitted procedures, all original lines,
the grouped glyph codebook, unchanged physical folds and shared
E1205 count law. Both word count and first cut are hidden. The
least-three-word eligibility cohort and age cap stay fixed.

Compute every line's sum-product, best and runner-up paths per
total word count, including the averaged opening probability.
Integrate all counts of all lines on a leaf. For a given line
multiply its best mask conditional on its count by that count's
marginal posterior. Compare across counts and include the runner-up
from the winning count. Treat any gap of at most 1e-10 natural log
units as tied and score ties as misses. Reflect reverse cuts into
original coordinates before scoring. Reproduce the unrestricted
E1236 leaf likelihoods, compare posterior scores with the recorded
mask and verify every retained winning path.

Primary exact mask recovery uses equal physical-group weight,
2,000 paired draws, and seeds 1238000 and 1238001. Require an
original-fit mean above .50 with lower bound above .50 and an
original-over-control gain above .05 with positive lower bound in
both directions and witnesses for EXACT_RECOVERY_ADVANTAGE.
If only the four relative gains pass, classify RELATIVE_GAIN_ONLY.
Otherwise classify CRITERIA_UNMET. Report all four absolute
rates and comparisons, count and first-cut accuracy, tie counts
and false or missed cuts. The endpoint concerns recorded spacing
on adaptive TRAIN. It does not establish a physical alphabet,
historical word segmentation, reading direction, or meaning.

Check exhaustive invented masks including ties and reflected
cut coordinates, off-fold joins, support and consistency between
the two lattice propagation orders. Use only exact E1165 TRAIN
frames and necessary phase-matched E1193, E1205 and E1236 archives,
one pass per input, view and phase. Freeze exposure histories,
CPU and storage limits before execution. No raw, image, protected
or external input, and no reopening of old scopes. Preserve
original partials and retire unused passes after failure.

Both exact frame history checks missed the bounded index.
Manually reconciled E1182, E1205 and E1236 identify the same
TRAIN frames and prior exposure. The one producer and one
auditor pass per view are forecast under six minutes and
32 MiB output each, with caps of 900 seconds and 128 MiB.
Start the auditor only after the producer completes.
