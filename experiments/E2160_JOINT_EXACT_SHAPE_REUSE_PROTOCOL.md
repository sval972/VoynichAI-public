# E2160. Exact reuse and shape redraw at the same complete word marginal

## Question and exact source boundary

E2159's opposing lag predictions for two pure
reuse mechanisms leave both open. Test whether
the two actions can coexist in one normalized
law that predicts complete held spelling and
joint recurrence. Compare independence, an exact
copy, a shape redraw and their combination.

Use one producer and one auditor on strict E008
`results/E008/v1/converted_loci.jsonl.gz`, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Preserve exact original physical folds, literal
page and original noninitial roles, separate
views and 5,000/12,676 word slots. Keep [literal
history](../data/metadata/20261118_E2160_E008_history.json)
and authored E2079, E2096, E2097, E2101, E2154,
E2158 and E2159 closure scopes. No old result
payload, raw, protected, historical, image or
outside material.

## Shared information and normalized forecasts

Use E2097's exact grouped complete word marginal
Q and size-marker masses B, summing membership
categories. Shape is typed width, initial q and
terminal y, as in E2159. Preserve the tail
beyond width 48 as a single extra outcome of
its own shape. Its occurrence is not supplied
for any prediction.

For a given observed earlier word u, compare
three elementary transitions. R draws entirely
from Q, T draws from Q restricted to u's shape,
and I copies u exactly. Both R and T are
idempotent, and composition of R with T in
either order gives R. All preserve Q. Let t be
the total probability of keeping shape and r
the probability of exact copying. The joint
transition is `(1−t)R + (t−r)T + rI`. At lag d
it has exactly the same form with t and r raised
to the power d. Qualify independent explicit
matrix multiplication and formula evaluation.

FRESH uses t=r=0. EXACT uses r=t at the common
fitted t. SHAPE uses r=0 at the same t. JOINT uses
both fitted values. Therefore the three dependent
arms have exactly identical conditional shape
probabilities at each anchor and lag, but may
differ in spelling and conditional familiarity.
All models forecast unknown width, familiarity
and complete spelling. When no same-role past
word exists on the literal page, all use Q.

## Fixed calibration and held studies

For a held fold f, use the next original fold
in cyclic order to calibrate and the other three
to fit Q. Require 300 adjacent opportunities in
six calibration groups per view and fold, as in
E2096. Base mass and all coefficients use equal
physical-group means on that same calibration
roster. Keep support and original receipts.
If a calibration cohort fails, report the
unassessable disposition without a fitted result.

For each earlier word let b be the Q mass of its
shape and a its conditional Q probability within
that shape. The model's expected same-shape
probability is `b + (1−b)t`. Its expected exact
repeat is `Q(u) + t(1−b)a + r(1−a)`.
Set t and then r by solving for calibration group
means of both events. Add one neutral expected
base-law observation through shrinking the two
empirical-minus-base means by n/(n+1), where n
is the calibration opportunity count. This keeps
positive spelling support. Use the frozen bounds
0≤t<1 and 0≤r≤t. Clip to the nearest endpoint
when required and retain unclipped estimates and
the residual after clipping. A boundary is a
scientific outcome. No different folds, rates or
horizon adjustments after observing held results.

The held forecasts use the last recorded same-role
word on each literal page. FULL and UNFAMILIAR
score complete words against the exact, shape and
fresh arms. Keep all original data admission rules
and support. Conditional scores do not give the
actual target's width or vocabulary label.

For a separate absolute diagnostic use the same
held target roster with three prior same-role words
for lags one and three. Each lag acknowledges its
own known anchor and marginalizes other words
analytically. Keep exact repeats, entire shape and
distinct same-shape outcomes at both horizons,
plus the finite fitting-known same-shape one-sign
substitution event at the latest anchor. Report
observed minus predicted rates and all events.

## Frozen assessment and closure

FULL needs 1,000 words in 20 groups. UNFAMILIAR
needs 150 in 15. Absolute diagnostics need 500
opportunities in 20 groups. Four main view/panel
cells require JOINT to beat all three references
by .02 bits under the usual group interval and
every-deletion rules. Joint adequacy also requires
equivalence of JOINT for the absolute repeat,
distinct-shape, total shape and substitution
diagnostics. Use .005 for repeats, .01 for
distinct shape, .02 for total shape and .005 for
substitution. Keep PREDICTIVE_ONLY, OPEN_OR_MIXED
and UNASSESSABLE_CALIBRATION distinct.

Use 2,000 paired equal-group resamples and seeds
2160000 plus 1,000 per view, 100 per score panel,
and 0–2 for exact, shape and fresh. Absolute tests
use 2160500 plus the view offset, ten per event
in order EXACT1, EXACT3, SHAPE1, SHAPE3, DISTINCT1,
DISTINCT3, SUBSTITUTION1, then the model index
FRESH, EXACT, SHAPE, JOINT. Shared shape summaries
reproduce the same exact rates in the three arms.
The fixed-score ranges omit model and selection
uncertainty on reused TRAIN. No historical process
or meaning follows from a good score.

Qualify exact finite powers, boundary and support
routes, both full invented phases and independent
result checks, plus 84 regressions. Local 240
seconds and 768 MiB per phase, 8 MiB encoded result
and 1 MiB progress. Checkpoint each fit and held
group. Preserve failures, retire unused passes after
an actual failure and close both exact passes. No
native rerun or calculation backfill.
