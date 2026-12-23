# E1473 — Separate sign effects account for most of the stopping gain

4 November 2026, cycle 80 block 1. `ADD_SUFFICIENT`,
independent `AUDIT_PASS`. Frozen in `77a3054f34`.

## Plain-language account

The preceding study found that two signs predict the end
of a word better than one. We asked whether those two
signs can contribute separately. The simpler model keeps
the same fitting counts for each pair and each sign's
association with stopping. It gives each sign a separate
effect on the odds of stopping. The fuller model allows
each exact pair to have its own effect.

Separate effects recovered most of the two-sign gain in
both transcriptions. The full pair model's extra gain was
small enough to stay within the preset band in both views.
The small gain in ZL has a positive interval, so some pair
information may remain even though the simpler forecast
meets the practical criterion. This is a comparison of
fitted stopping rules and falls short of an intermediate
breakthrough.

## Frozen results

Equal-group bits per scored decision, with paired 95%
resampling ranges.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Additive minus one sign | +.021917 [+.018324, +.025727] | +.012257 [+.010067, +.014357] |
| Full pair minus additive | +.002346 [+.000040, +.004742] | +.000944 [−.000332, +.002300] |
| Full pair minus one sign | +.024263 [+.019590, +.029295] | +.013201 [+.010649, +.015873] |

The original 20,719 ZL and 53,948 IT decisions all remain.
Within each age-and-role cell, both fitted two-sign models
use the same observed pairs and smoothing. The additive
projection preserved the smoothed pair exposure and both
sign-by-stop margins. There are 105 scaled tables per
witness, all within relative margin error of 10⁻¹².
Every saved E1472 event and support digest and line-level
two-versus-one score was reproduced. The intervals use
this study's own registered resampling seeds.

Producer 8.78 seconds and auditor 9.68 seconds. The audit
used alternate scaling order, count subtraction and
rational baseline probabilities. Six derived TRAIN passes
closed. The inference is conditional on the supported
ages, roles and literal transcriptions, with no historical
state or language attribution.

## Next decision

Screen whether one preceding-sign effect can be shared
across age and line role. Keep the detailed baseline for
age, role and recent sign, and compare a single preceding-
sign effect with the separate age-and-role-specific effects
from this study. The two rules predict different stopping
odds where the same preceding sign occurs at several ages
or roles. Use identical smoothing and scored positions.
A shared effect would constrain the complexity needed for
this particular stopping forecast.

[Protocol](../experiments/E1473_STOP_PAIR_INTERACTION_PROTOCOL.md) · Closure
