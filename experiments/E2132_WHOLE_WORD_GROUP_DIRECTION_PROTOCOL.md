# E2132 — Whole-word prediction with reversible or directed fragment transitions

## Shared information and probabilities

Use original strict E008 noninitial words from both transcriptions
separately, with the same five E005 physical folds, documented fitting
fragment paths and original roles used by E2089 and E2090. There is no
supplied held word width, fitting membership, previous word, held parse,
number of units or alternate spelling. The maximum observed width only
bounds the dynamic-programming table. Fits always use off-fold data.

REV_GROUP and DIR_GROUP are the same E2131 grouped first-order
transition fits with identical start distributions, per-unit stop
hazards and supported fragment spellings. REV_GROUP symmetrizes the
same smoothed emitting joint counts and renormalizes continuations.
DIR_GROUP retains the original directed continuation rows. DIR_GROUP2
uses the original E2089 directed two-unit law. TYPED2 and CAL_CLOCK
reuse the established E2090 benchmarks. All group-based models sum
over every path with the observed complete typed surface. For each
role and fold, use the original independent exact width sums to
normalize the stopped group law and give all models CAL_CLOCK's
total mass for each visible width. This experiment omits the binary
position potential of E2131 in favor of the E2090 complete word law.

Apply E2090's exact joint width and familiarity projection. Every
model assigns the identical CAL_CLOCK mass to the set of known and
unfamiliar spellings at each role and width. Within each set, its
relative spelling probabilities stay unchanged. This remains a
complete prediction, since all sets have their original CAL_CLOCK
probabilities without knowing the held set. Preserve the raw
directional score difference and its category budget component
alongside the adjusted comparison. Their exact score identity is
checked per observed word. Comparators use the same stock.

## Decisions and controls

Co-primary DIR_GROUP minus REV_GROUP in the full and realized
unfamiliar panels of both views. A common directional advantage
requires positive directional gains over reversible and CAL_CLOCK
in all four comparisons. A common reversible advantage requires
negative directional gains with positive reversible over CAL_CLOCK
in all four. Exact equivalence in all four with both grouped laws
beating CAL_CLOCK supports parity. All other supported results are
open or mixed. Keep deficient support distinct.

Evaluate familiar occurrences, both original unadjusted and
allocation effects, each one-unit law against TYPED2, and directed
two-unit gains. Keep exact same-role repeat residuals and the matched
unfamiliar-probability residual as absolute adequacy checks. The
repeat probabilities score the exact previous same-page same-role
spelling for the current position while the fit has no access to
prior held words as predictors. As with E2090, the earlier word
defines a repeat event only. These checks do not rescue the primary.
A predictive advantage alone does not imply adequacy as a generator.

Maintain E2090's support of 1,000/20 full, 150/15 familiar
and unfamiliar, and 500/20 calibration. Use .02 bits for prediction,
five percentage points for unfamiliar calibration and .5 points for
repeat calibration. Equal physical group means, 2,000 paired fixed-fit
draws and the established guard and deletion decisions. Seeds 2132000
plus 1000 per view, 100 per panel and listed metric index. Replay
E2090's published directed-two versus directed-one and benchmark
results from authored means, with its original output payload closed.

Check source history and closures before registration. Use one new
exact strict E008 producer and one auditor phase. Qualify independent
full invented paths, complete surface and width sums, fixed-category
mass and allocation identity, detailed balance, and 84 regressions.
Each phase has a 240-second and 768-MiB limit, 1-MiB checkpoint and
8-MiB decoded result cap. Preserve any original failure and retire
unused passes. No protected, raw, image, older result, historical or
external source is included. The measurements concern spelling
forecasts, with historical association and meaning still unresolved.
