# E1330 — Matching fitting weight produced a smaller point gain than adding distinct lines

4 November 2026. Cycle 51 block 5. Freeze `dccf2c5ac8`.
Outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

Adding distinct IT lines from the same manuscript faces had restored
a continuation gain. The larger fit also gave the smoothing rules less
relative influence. We tested whether that alone was enough by giving
each original observed count about 2.4 times its previous weight. We
kept the relative frequencies, fitting locations, class labels and
held-out lines fixed. The weighted total exactly matched the larger fit.

Reweighting gained about .061 bits per line in each transcription, versus
.368 and .330 from adding distinct lines. The estimated advantage from
distinct lines over reweighting was therefore .307 and .269. Both
uncertainty ranges crossed zero. The frozen comparison established
neither an advantage beyond weight alone nor sufficiency of weight alone.

The comparison isolates a uniform change in how heavily the observed
counts outweigh the model's fixed smoothing. It cannot isolate every
possible effect of sample size. No historical cause, reading or
intermediate breakthrough is established. Close the fitted-population
comparisons. A more direct next question is whether the continuation
gain reflects the choice of the next sign or the decision to end a word.

## Frozen results

Equal physical-group bits per held-out line. Positive favors the first arm.

| Comparison | ZL mean and 95% group-resampling range | IT mean and 95% group-resampling range |
| --- | ---: | ---: |
| Scaled minus common | .060656 [−.065749, .188395] | .060566 [−.068014, .188932] |
| Enlarged minus scaled | .307218 [−.043202, .653160] | .269449 [−.076596, .600373] |

Pooled scaled gains were .035978 and .030541. Pooled enlarged-minus-scaled
gains were .225703 and .220645. Negative group counts were 16/19 and 15/13,
respectively. All 679 lines and 43 groups remained, and the two contrasts
sum to the original E1329 effect for every group. Exact fold ratios ranged
from 2.38826 to 2.44397. The scaling matches overall event mass and retains
common-fit proportions, while the enlarged model has different individual
class and context masses.

## Verification and closure

The audit independently reconstructed rational weights and verified fit
margins, normalization and held-out scores. An initial owned fixture
passed score tuples to a verifier that treats tuples as scalars. Presenting
those pairs as lists resolved the comparison before any native read.
No scientific rule or tolerance changed. All 45 checks then passed.
Producer and audit took 39.66 and 30.83 seconds. Compressed numeric
packets total 346,035 bytes.

All twelve exact derived TRAIN passes are closed. No original annotations,
raw or protected material, images or external sources were used. Weekly
allowance measured 48% used and 52% remaining. The secondary window was
unavailable.
