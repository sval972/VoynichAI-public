# E2150. Two-unit direction at the same stationary adjacent-pair distribution

## Competing explanations

E2133 and E2149 find that the directed two-unit
continuation predicts complete words better than a
matched reversible law. Their start and stop factors,
widths and vocabulary budgets match. The underlying
stationary ordered-pair probabilities can still differ
because averaging a directional flow with its reversal
changes its pair margins. The old direction gain may
depend on that difference, or it may survive when the
two laws differ only in their triple ordering at those
common stationary pair probabilities.

## Source and roles

Use one producer and one independent auditor pass of
`results/E008/v1/converted_loci.jsonl.gz`,
SHA256 `b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Retain the exact E2149 strict original TRAIN eligibility,
documented grouped spans, same-page role sequence,
5,000/12,676 noninitial words, separate ZL and IT views
and five original physical-group folds. Fit every model
on the other full physical folds in each witness.
No earlier experimental payload enters.

Literal source-history lookup.
Reconcile E2089, E2090, E2132, E2133, E2134, E2137,
E2148 and E2149. The local history index has incomplete
coverage. No new permission, independence or freshness
follows from the index. All old exact passes stay closed.
No image, raw, protected, historical or outside data.

## Common ordered pairs and two triple fits

For each original fitting role, calculate the integer
open fragment triples C and open adjacent pair counts A
from the actual fitting words. Define P by symmetrizing
A, adding 1/n to every cell for n supported fragments,
and normalizing. For raw open smoothing use the E2149
symmetric stationary product prior P(a,b) P(b,c) / P(b).
The prior mass is 20 times the number of occupied actual
directed pair cells, with minimum 20. No word-specific
wrap is counted in either new raw table.

Use C plus the common prior for the directed table.
For the separately projected reversible table average
the raw table with its path reversal. For each pivot
sign b project both
positive a-by-c tables onto exactly the same row
margins P(a,b) and column margins P(b,c).
Use the minimum KL divergence of each positive fitted
table from its own smoothed input. Rescaling cyclically
to the row and column targets finds this constrained
solution. Positive support and strict convexity make
the solution unique. A log ratio of the fitted and
input tables that is a row multiplier plus a column
multiplier certifies the stationary point. The auditor
checks this condition by all four-cell differences.

Either projection has stationary outgoing and incoming pair
probabilities P because both sets of margins equal P.
The reversible input and margins are symmetric in a
and c, so its unique solution is also symmetric.
Roundoff is checked before explicitly symmetrizing
that law and checking the margins again. Use at most
768 rescaling iterations on each flow. Both the direct
producer and independent log-domain auditor require
maximum relative marginal error at most 2e−13.
Check the log scaling certificate within 5e−11 and
replay the common pair distribution from the resulting
conditional continuation probabilities within three
times the marginal tolerance. Preserve the reversible
symmetry and complete shared stopped edges exactly.

Also average the fitted directed flow with its reversal.
This is REV_PAIR, the exact paired reversible comparator.
It keeps the common pair margins and the total mass of
each triple and its reversal. Subtracting it from the
directed flow leaves only an antisymmetric component.
Check that identity and the same margins numerically.
REV_PROJECTED is the separately optimized symmetric
alternative and can have a different symmetric component.

Use the conditional next-group probabilities from all
three fitted flows, with the same original E2133
two-unit start and stop factors. The stationarity claim
applies to the continued choice flow. The full stopped
law has separately held word-edge factors. Sum all
possible grouped paths for each visible typed word.
Use the same 48-width support and exact role-specific
width and familiarity calibration to CAL_CLOCK.
No actual held width, familiarity or type is given
to the model. Retain both unchanged E2149 minimum
completion laws, the original noncyclic directed two-group,
TYPED2 and CAL_CLOCK
as same-fit comparisons. The earlier results stay
unchanged.

## Frozen outcomes and checks

FULL requires 1,000 words and 20 physical groups.
UNFAMILIAR requires 150 and 15. Directed over each
reversible law and directed over CAL_CLOCK at the same
stationary pair distribution must all be POSITIVE in
both panels and both views to retain the direction
claim in this comparison. Equivalence or loss versus
both reversible laws throughout, with REV_PROJECTED above CAL_CLOCK
throughout, supports the simpler rival. Retain the
mixed and unsupported outcomes. Old comparisons and
diagnostics cannot substitute for a failed primary.

Use equal physical-group bits, 2,000 paired draws,
all deletions and the .02-bit margin. In order the
contrasts are DIR_PAIR over REV_PAIR, REV_PROJECTED
and CAL_CLOCK, REV_PAIR and REV_PROJECTED over
CAL_CLOCK, DIR_MIN over REV_MIN, DIR_PAIR over DIR_MIN,
REV_PROJECTED over REV_PAIR, DIR_NONCYCLIC over DIR_PAIR,
and DIR_PAIR over TYPED2. Seeds 2150000 plus 1,000
per view, 100 per spelling panel and contrast index.
Repeat residuals use original earlier same-role words
and the E2149 .005 margin, seed 2150500 plus 1,000
per view and the model index. Common unfamiliarity uses
the .05 margin and 2150600 plus the view index times
1,000. Report raw and calibrated direction and their
exact vocabulary-shift decomposition. The fixed
score bounds do not include fitting/selection
uncertainty or prove a physical unit or reading.

The earlier two-projection owned rehearsal is retained.
The exact triple-mass twin was added before registration
and before either source phase. Qualify a known
asymmetric triple flow with identical pair margins, a
symmetric control, the exact reversal mean, independent
complete scaling and both full revised invented paths.
Run 84 targeted
regressions. Cap each local pass at 240 seconds,
768 MiB, 1 MiB progress and 8 MiB encoded output.
Checkpoint per group. Preserve an original failure
and retire unopened passes if consumed. Both exact
passes close without rerun or backfill.
