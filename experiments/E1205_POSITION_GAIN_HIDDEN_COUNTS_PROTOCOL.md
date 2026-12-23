# E1205 — Does the position advantage survive hidden word counts?

Cycle 27 block 5. Register before implementation and new TRAIN or archive reads.

E1204 found a position advantage without visible spaces, while supplying the
true count. E1180 and E1181 removed count for another set of spelling models.
E1129 established the shared shape-two Gamma-Poisson count baseline. Apply
that count family to the fixed E1198/E1204 laws to test this remaining
annotation dependency. Reject another age or count-family grid. This is the
last native annotation-removal variant of this model sequence.

Use the exact two E1165 TRAIN frames and corresponding E1193, E1198 and E1204
numeric outputs. One pass per named frame and per respective numeric file
per phase. Frame history lookups missed the bounded index. Manual review
reconciles E1165 and all three numeric studies and their closed uses. Same
unit, line and physical-fold selection as E1204. No raw text, images, new
sources or protected input. Keep all exclusions and separate witnesses.

## Law and verification

Keep the E1204 fixed POOLED_SEP, POOLED_FULL, AGE_SEP spelling models and
common stopping. Supply the first word and observed grouped tail stream.
Supply the eligible line opportunities in each original physical group.
For the number K of later words, draw one rate per physical group from
Gamma(shape 2, rate 2/mu). Given that rate, each line's K is 2 plus an
independent Poisson count. Fit mu as the exact mean K−2 on the other physical
folds of this same eligible frame. Reuse this one common count law for all
rivals, and never fit it on the query leaf. The shift of two matches the
three-total-word admission rule after paying the first word.

Compute the unspaced probability for every compatible count K from 2 through
the observed number of glyphs. Include zero mass where the maximum word age
rules out K. No truncation or renormalization of the prior. More words cannot
generate the observed stream. Combine line factors divided by (K−2)! into a
positive polynomial and integrate each coefficient against the shared Gamma
law using the E1180 production and audit integrators. The original K is never
an argument of the count-marginal scorer. Use it only after scoring to verify
the exact E1204 count-conditioned values and for the posterior-count diagnostic.

Audit all count coefficients using a backwards remaining-word recurrence,
the independent balanced convolution, and exact source and fold checks. Test
exhaustive count placement, one-symbol length normalization, tiny probabilities
and a brute-force Gamma integral over toy group count choices. Record zero
count coefficients explicitly. No conditional-on-observed-length likelihood.

## Frozen endpoint

AGE_SEP minus POOLED_FULL in bits per all grouped tail glyphs within each leaf,
then equal leaves, 2,000 paired draws with seeds 1205000 plus view index.
`POSITION_ADVANTAGE_WITH_COUNTS_HIDDEN` requires mean >.005 and lower bound
above zero in both witnesses. Otherwise `MISSED`. Keep AGE_SEP minus POOLED_SEP,
the known-count contrast and the posterior count-vector contrast as diagnostics.
No unregistered model or subset if the primary misses. A pass would preserve a
predictive constraint with spaces and counts latent. First words, original
grouped glyphs and training annotations still matter, with no inferred readings.

Forecast under two minutes per phase and 32 MiB output. Hard caps 600 s and
128 MiB. Preserve partials and close all consumed or retired passes without
retries or retuning. No further annotation-removal variant in this cycle.
