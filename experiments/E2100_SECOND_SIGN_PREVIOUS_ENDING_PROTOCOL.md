# E2100 — Complete second-sign forecasts from two prior endings at the same first-sign probabilities

## Cohort, fit and history

One exact strict derived E008 TRAIN pass per phase across
the two separate E008 typed witnesses. Four physical
folds build and the remaining fold scores in all five
rotations. Use E2098's literal two-sign complete base Q
at the exact typed width, opening q, ending y and finite
fitting-vocabulary marginal from the off-fold grouped
E2097 reference. Fit all role-specific laws using the
complete original noninitial baseline word population.

Only score a target where two original earlier noninitial
words are present at consecutive positions i−1 and i−2 in
the same recorded locus. First words, missing positions
and other lines contribute no donor. The shared target
and fitting rosters apply the same selection. Only the
final literal character of the respective prior word
affects each forecast. No target spelling, width, first
sign or familiarity is supplied. Fit a separate second
sign table at lag one and lag two with identical original
target positions and support. For each role and first
sign, pool same target choices for one smoothed background
using .5 pseudocount per typed sign. Smooth each prior
ending row with 20 pseudo-observations from this shared
background. The factor for a given donor ending and
candidate first and second sign is row probability divided
by this background probability. Missing donor rows give
the identity factor. Fit no strength and make no fallback
to another history if results are open.

## Exact common marginal

BASE uses Q. To predict a candidate w of length at least
two, IMMEDIATE and EARLIER multiply Q(w) by their factor
for its first and second signs, divided by the average of
that factor across all possible words in its richer class
F(w). The class holds width, literal first sign, final-y
flag and fitting-vocabulary membership. Therefore the
probability of every F is identical in all three laws,
separately for any two donor endings. Width one stays
exactly Q. No current first sign is supplied. Its marginal
remains Q before the full word is seen. The known y-to-q
dependency cannot be allocated to the second sign by
changing the probability of actual first q.

Compute raw literal first and second emission probability
and sum all remaining completions for each width and y
flag using the stop-conditioned order-two tail array.
Subtract the exact known contribution within each cell
to recover unfamiliar mass. Use full supported masses
with no probability floor. Cells of size zero remain zero.
The E2098 shape multiplier is constant within F, so it
cancels in the factor normalizer. Verify all first-sign
class totals per role, fold and donor ending. Only the
finite evaluation table ends at the largest required
width. The complete law keeps all longer words defined.

## Outcomes

Primary contrasts compare all complete word scores among
the three laws. Require 1,000 targets in 20 physical
groups per witness. Use equal group means and 2,000
paired group resamples. A positive or negative score
requires .01 bits per word at the point and all group
deletions and the appropriate range sign. A winner beats
both rivals in both views. If both history models beat
BASE and there is no winner, record an ending gain with
distance open. If both are equivalent to BASE under the
full .01 interval and all deletions, record equivalence.
Other informative outcomes remain open. Retain each
comparison and all changed-score coverage, including
cases where the two donor signs coincide. Unfamiliar
word scores use the same complete forecasts with a
150-slot and 15-group support requirement.

Report causal adjacent exact repeats, known one-sign
variants at the previous fitting-known anchor, and
unfamiliarity at the same histories. Use the exact E2096
known replacement definition and .005 error bands for
repeat and variant rates, .05 for unfamiliarity.
These panels require 500 targets in 20 groups. Known
replacement requires 20 events in eight groups.
The readings may share errors and remain reused TRAIN.
The scores do not predict manuscript line length,
authenticate writing order or identify meaning. Overall
score contrast and absolute adequacy stay separate.

Use 10^−9 numerical guard, seed 2100000 plus 1000 for
the second witness, 100 per panel and contrast or model
index. Panel order is all, unfamiliar score, repeat,
replacement and unfamiliar rate.

## Verification and stopping

Exhaustive small-alphabet prefix partition, fixed
first-sign probabilities and true immediate-only
second signs. Check blocked, missing and initial
donors. Exercise both full invented paths. Audit
direct coordinate histories, independent grouped
and typed path sums, fit stock, probability budgets
and the actual outputs. Each phase is limited to
240 seconds, 768 MiB, 1 MiB progress and 8 MiB decoded
results. Preserve exact partial and source journals,
retire unopened phases after failure and never retry
native. No source scope beyond the two fixed E008
derived passes.
