# E1400 — Does the spread of word lengths persist across neighboring lines?

Cycle 65 block 5. Freeze before reading the two phase-specific numeric inputs.

## Decision

Select a test of residual line shape. At the same word and glyph counts, a
line can use relatively similar word lengths or a mix of short and long
words. A locally persistent line process predicts neighboring spread scores
closer than an endpoint-preserving shuffle. An exchangeable run process does
not. E1155 and E1190 measure profile persistence, E1361 and E1363 measure
total glyph extent, and E1360 examines word count at given extent. None
isolates dispersion of word lengths conditional on both counts. Park further
within-line length-order variants and new physical-source access.

## Frozen score and geometry

Use E1397's complete literal length records and E1361's conservative verified
runs. Join every line by source index, locus and group. Verify each archived
glyph count against the sum of its word lengths and preserve all line and link
identities. Let K be the line's word count, G its glyph count and S the sum
of squared word lengths. Fit a single length distribution per view and fold
using all words in the other folds, with a half-count on each length 1–64.
Take the conditional mean and variance of S under independent lengths given
exact K and G. Use the centered score (S−mean)/standard deviation, rounded
to the nearest millionth. No query-fold counts, role fits or tuned cutoffs.

In a composition with deterministic S, retain its identity and break the run
at that line. Never bridge it. On each remaining segment fix the first and
last residual in place and uniformly permute the interior residuals. Measure
expected minus observed sum of absolute differences across verified adjacent
links. Use E1363's exact endpoint-conditioned reference on scaled integer
scores. Report the fully shuffled, endpoint and interior-link components as
diagnostics. Keep short and invariant segments with their zero contrasts.
The independent length fit supplies a size adjustment. Its distributional
adequacy and the cause of any order dependence are outside this comparison.

## Support and outcomes

Require 100 retained links across 15 groups, and 40 links across ten groups
in segments with at least two distinct interior residuals, in both witnesses.
Otherwise support only. Use equal physical-group means per retained link in
standardized score units and 2,000 paired group draws, seeds 1400000/1.
LOCAL_SIMILARITY requires both endpoint-fixed means >.15 with positive lower
bounds. Mirror for LOCAL_ALTERNATION. SMALL_RESIDUAL requires both ranges
within [-.15,.15]. Otherwise unresolved. No causal, language or reading claim.

## Verification and scope

Two numeric archive passes per phase, four total. Producer propagates the
mass, first and second moments by convolution. Auditor independently uses
coefficients with one or two marked terms. Check both against exhaustive
short compositions. Verify fold counts, deterministic cases, zero bridges,
original geometry and the exact shuffle decomposition. Retain numeric
identities and effects only. Cap each phase at 90 seconds and 4 MiB per
decoded input and output. Preserve partials and retire unused passes after
failure. No original frames, raw, protected, images, external access,
generation or earlier verifier replay.
