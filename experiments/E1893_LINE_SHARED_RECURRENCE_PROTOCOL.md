# E1893 - Is familiar recurrence local or shared across the line?

## Question

E1892 finds distinct scoring gains for local exact and edit
preferences, but misses the combined score and rate rule. A local
transition predicts a direct effect at adjacent slots, with any
distant effects transmitted through intermediate familiar slots.
A shared line influence predicts dependence even across gaps.
Compare those explicit alternatives at the same per-slot spelling
probabilities. E1209–11 concern supplied inventories and a separate
latent-repeat spelling model. E1287–88 and E1787 leave the cause of
the line inventory unresolved. E1893 models both exact and edit
preferences and generates the familiar word identities itself.

## Scope and model

Exact derived E008 TRAIN archive only, SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8,
one producer and auditor pass each. The bounded hash lookup returns
UNKNOWN, reconciled with E008, E1209–11, E1787 and E1889–92.
All prior passes remain closed. No protected, raw, image, outside
or historical data and no retry. Reconcile geometry and adjacent
familiar exact and one-edit counts against the closed E1892 records.

Use E1892's independent width-conditional MIX spelling probability
given actual familiarity. Word widths, line sizes, slot indices and
familiarity are supplied. Keep the readings separate. Treat gaps
at unfamiliar positions as actual gaps. Unfamiliar words have the
same independent factors in all full-line scores, so their identities
need neither be predicted separately nor generated for the familiar
recurrence checks.

CHAIN applies the E1892 exact and one-edit corrections to adjacent
familiar slots. SHARED chooses an unobserved center uniformly among
the familiar positions of a line. Draw its word from that slot's
marginal. Conditional on the center word, draw every other familiar
word using the same exact/edit correction with the center. IID draws
each slot independently. An edge whose widths differ by more than one
has factor one in all laws. Score SHARED by averaging the joint
probabilities over center positions before logging. Both dependence
models preserve every individual slot marginal and use no words from
the evaluated line as supplied donors.

Calibrate CHAIN and SHARED separately by complete-line likelihood
on the next cyclic outer TRAIN fold, fitting provisionally outside
both calibration and held folds. Refit the slot law outside the
held fold. Use the same grid for both, nonnegative weights in steps
of .15 with total at most .90. Scores are per original noninitial
slot, equal physical groups, with deterministic ties to 12 decimals
and smaller total then edit strength. Both models have the same
parameter count and fitting budget.

## Tests, interpretation and resources

Require three calibration groups and 25 familiar pairs per fold,
zero held familiarity mismatches, and 20 physical groups and 200
pairs per witness and distance panel. Evaluate exact matches and
one-edit pairs on consecutive slots and on all nonconsecutive
within-line familiar slots. All held geometry, including widths,
is matched across observed and generated cohorts. Different shapes
can contribute to the two panels, so compare observed counts
to predictions for each panel. Use 19 fixed independent simulated
cohorts. A rate passes if observation lies within the cohort range
and is within .005 of its median. Retain group-bootstrap summaries
conditional on fitted strengths and simulated counts.

A winner must pass all four recurrence rates in both witnesses,
beat IID by .015 bits per original noninitial slot, and beat the
other dependence law by .005. The score margins must hold at the
point and every deletion and have positive 2,000-draw group
intervals in the winning direction. Seeds are 1893000 and 1893100
with fixed fold, law, group and metric offsets. Distinguish support
failure, a partial score or rate fit, and a joint winner. Even a
winner here leaves between-line dependence and familiarity itself
unexplained.

Verify two-position equivalence and a three-position separation,
gap accounting, both event definitions, and full-size separate
invented phases. Expected under 140 seconds per phase with a
checkpoint per fold, a hard 300-second and 512 MiB limit, and
16 MiB result cap. Preserve any original failure.
