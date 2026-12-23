# E1919 - Page effects in the stronger sign model fall within practical equivalence

## In plain language

The preceding experiment showed that sharing short
sign patterns across a page helps a model that looks
back one sign. A fixed model that looks back two signs
predicts better overall. We combined both ideas by
keeping the stronger model's usual probabilities and
allowing only its fallback probabilities to vary
across a whole page or separately by line. Both
adaptations slightly improve scores. Their advantage
falls inside the small difference we agreed to treat
as practically equivalent. A remaining question is
whether the small average gain hides a large difference
in the much rarer event of a word form recurring on
several lines.

## Evidence

All 682 ZL and 1,575 IT strict lines retain E1918's
exact lengths, page rosters and held training event
counts. The STATIC_TWO page scores agree with E1918
FIXED_TWO for every page. PAGE_BACKOFF and LINE_BACKOFF
use the same prior and initial next-sign probabilities
as STATIC_TWO. They also have the same probability
for a single line before other page lines are considered.
Only the scale at which their lower-order probabilities
are shared changes.

| Forecast contrast | ZL bits/sign [interval] | IT bits/sign [interval] |
|---|---:|---:|
| PAGE_BACKOFF − STATIC_TWO | +.00352 [.00159,.00666] | +.00215 [.00107,.00357] |
| LINE_BACKOFF − STATIC_TWO | +.00177 [.00017,.00461] | +.00048 [.00010,.00096] |
| PAGE_BACKOFF − LINE_BACKOFF | +.00175 [.00099,.00262] | +.00167 [.00085,.00274] |

All three differences have positive points and group
intervals. All means, deletions and 2,000-draw intervals
also remain within ±.01 bits per sign in both readings.
No direction meets the practical winner rule, and the
registered outcome is SHARED_TWO_CONTEXT_BACKOFF_OPEN.
This practical equivalence concerns the tested log
scores on eligible TRAIN. With fixed smoothing mass
20, the adaptable portion of each transition shrinks
as it gets more exact training observations.

The independent auditor integrates grouped binomial
factorizations rather than the producer's normalized
eventwise coefficients. All page likelihoods agree
within 5.46e−12. Full native phases took 7.66 and
14.59 seconds below 97 MiB. Freeze
dba5b90232ef770112cc8f5467887dc13ffa5bf5.
The two exact E008 TRAIN passes are closed. No protected
or raw material, images, new retrieval or retry.

## Inference and next step

The large short-context page gain in E1918 attenuates
when page variation acts through the existing stronger
forecast's backoff. These calculations leave other
ways to combine page patterns and strong local structure
open. The next comparison will generate new continuous
signs at the observed line lengths from PAGE_BACKOFF
and STATIC_TWO and apply the exact same E1912 spacing
law to both. It tests a different observable, cross-line
recurrence, along with inferred count and novelty. It
will retain the present log score equivalence. None of
these results establishes intended divisions or meaning,
or meets an intermediate breakthrough standard.
