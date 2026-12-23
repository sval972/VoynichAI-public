# E1868 - Whole words versus proper word edges at the same cut widths

## Decision

E1859 predicts unfamiliar final words by joining complete familiar
words. E1858 finds few same-letter recorded alternatives that realize
these splits. E1867 finds a fusion score gain on intact endings of the
expanded form of a known edition without removing spaces. Compare
explicitly whether the useful pieces need to be complete words. E1165
compared independently recombined word parts with their original
pairing across all roles and without supplied lengths. This study
compares proper edge fragments with whole components on the exact
same latent cut-width distribution and the same held final words.
Keep E1165's negative result and closed passes.

Park using a score to assign a native space, and park more free width
variants after E1866's partial success. A complete-word preference
would narrow the tested explanation to the particular familiar word
stock. An edge-fragment preference would support productive spelling
material as a rival explanation. An open result does not distinguish
the specified sources. Use only E008 derived TRAIN. Exact SHA lookup
misses bounded coverage. Reconcile with E008, E1165, E1857-59 and E1866.
One pass per phase, no older result payload, protected, raw, historical,
images or outside access. No retry.

## Equal cut law

Supply each final width and role, with no preceding words. Use the
same noninitial fitting words and BASE shared complete spelling as
E1859. Require the two-component law for both rivals. At width n,
give each cut j probability proportional to the product of fitting
complete-word occurrence counts at widths j and n-j. Use identical
cut probabilities for both and sum over every proper cut.

WHOLE draws a complete empirical fitting word at each piece width.
EDGE draws a proper prefix at j and a proper suffix at n-j from
longer fitting words, independently. Each longer word contributes
its occurrence count once to each applicable side and width.
If either edge table is empty, use WHOLE at that cut in both models,
retaining its probability. An unsupported total width uses BASE.
Each model mixes its one branch with BASE at one fitted rate, tuned
with E1859's exact nested group scoring and rate grid. Report all
fit and fallback support. No selected cuts, novelty labels or held
groups enter model fitting. Keep openings out of the fit, allowing
them only to veto novelty.

## Frozen decision and generation

Primary complete held score on novel finals, equal group weighting.
Report all finals and diagnostics split by whether the novel final
admits any two-piece complete decomposition in the outside-fold
noninitial stock. Keep both strata regardless of signs. Require 25
groups and 200 novel finals per witness, and positive edge support
at a cut of at least 100 novel-final widths in each witness.
A winner must beat BASE and the other branch by .025 bits per novel
final in the full point and every group deletion with positive
lower endpoints in both witnesses. Use 2,000 group resamples and
seeds 1868000 plus 100 times witness index plus fixed panel and
contrast offsets. Require the mean all-final score against the
other branch to be at least -.025 in both witnesses.

Generate final words at the supplied widths and roles, 19 cohorts
per law. Require the winner to reproduce both the novel-final rate
and the rate of complete two-piece decomposition among novel finals,
with equal-group averaging, observed value inside simulated extremes
and median distance no more than .05 for each diagnostic. Retain
separate forecast and joint generation decisions. No claim about
actual boundaries follows even if one source of pieces wins.

Verify exact shared cut weights, exhaustive small-stock whole and
edge laws, width fallback, exact positive/negative word examples,
conditional sampling, fold isolation and full-size invented phases.
Expected under 90 seconds per local phase, hard 300 seconds,
512 MiB and 16 MiB output. Checkpoint each fold and cohort.
