# E1426 — A simpler Currier adjustment leaves the q side gain intact

4 November 2026. Cycle 71 block 1. Freeze `a6ede77509`.
UNQUALIFIED calibration, SIDE_GAIN residual. Independent AUDIT_PASS.

## Plain-language account

The previous Currier adjustment fit separate rates in many small
contexts and made independent-run forecasts worse. We tried a
simpler version. Each Currier cohort received one multiplier
for the odds of a `q` opening, fitted on other folios. We kept
the same lines, local contexts, and run structure.

The simpler adjustment did not reliably improve independent-run
prediction. The gain from sharing a state across runs on the same
folio side remained positive in both transcriptions. These results
constrain the two tested adjustments. They leave open whether a
different cohort or layout model could account for the gain.
We will set aside additional Currier adjustments.

## Evidence

Scores are equal-physical-group bits per additional run with
paired resampling ranges.

| Witness | Adjusted minus pooled independent runs | Adjusted side minus run | Reduction in side gain |
|---|---:|---:|---:|
| ZL | +.016536 [−.066609, .089495] | +.019145 [.001949, .037379] | +.000313 [−.005434, .005289] |
| IT | −.004902 [−.108183, .084110] | +.063548 [.006532, .126634] | +.003779 [−.005994, .013733] |

The joint independent-run qualification required a gain greater
than .01 bits and a positive lower endpoint in both witnesses.
It failed. The residual side comparison passed its own criterion.
The pooled-side means, +.019458 and +.067327, reproduced E1425.
All 602 additional runs and 10,630 labeled targets were retained.
Both support gates passed. The fitted A multipliers ranged from
.641 to .803 in ZL and .563 to .895 in IT. The B multipliers
ranged from .907 to .936 and .949 to .993. The multiplier
differences on fitting folios are descriptive.

This remains an association on reused TRAIN folios and related
transcriptions. It does not establish a writing process or
meaning and falls short of an intermediate breakthrough.

## Verification and next step

Independent float and decimal calibration agreed with the
floating and exact count calculations and the two side scoring
paths. The audit checked the matched line and geometry records,
off-fold fitting, normalization and numeric serialization.
Eight sealed TRAIN passes are closed.

The next candidate should check whether the already authorized
derived validation ledgers contain enough frozen geometry and
eligible opportunities to transport the pooled side comparison.
Use only the standing boundary if the exact question is feasible,
and treat reused validation as transport. Park the route if the
geometry or authorization does not cover the required inputs.
