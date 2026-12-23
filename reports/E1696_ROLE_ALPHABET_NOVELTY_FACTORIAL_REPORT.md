# E1696 — Separate line-role tables account for nearly all of the novelty-floor shift

## In plain language

The historical comparison changed two things about the Voynich
model. It pooled spelling counts across line positions and changed
the way rare signs were handled. Here we crossed those choices
while keeping the first positions and vocabulary fixed.

Fitting separate counts for line roles accounts for almost the
entire change. It makes the first-word forecasts worse and raises
the number of unfamiliar words that the model must generate.
The alphabet choice has a much smaller effect. Pooling improves
forecasting and still leaves too much predicted novelty on first
positions. The next study asks whether useful sign-pair patterns
come from spelling regularities or from systematic differences
between transcriptions.

## Frozen evidence

ROLE_DOMINATES_NOVELTY_SHIFT, AUDIT_PASS 1.137e-13.
Freeze cd5b70f0ede15404e154bbaa690797f53a7a6b7d.
Both witnesses reproduce the E1687 admitted counts and
1,526/3,067 exact seed positions. Stocks and one-eighth splice
terms are common across all four fits.

| Contribution | ZL | IT |
| --- | --- | --- |
| Role, expected novelty per 1,000 | +75.831 [61.698,91.992] | +54.011 [43.239,65.899] |
| Alphabet, expected novelty per 1,000 | +.119 [.103,.137] | +.111 [.082,.147] |
| Role, proper binary seed bits | −.18904 [−.25029,−.13071] | −.17457 [−.22916,−.12827] |

Original role-specific fixed floors are 450.312/358.212 per
1,000 versus observed 329.435/301.847. Role-specific adaptive
floors are 450.125/358.026 and also violate. Both pooled laws
miss the obstruction criterion. They reproduce the role-neutral
historical comparison's native forecasts under adaptive smoothing.
For the first slots alone, observed novelty is 382.651/383.790
and even pooled adaptive forecasts are 516.397/498.053. The
role factor changes the strength of the compulsory floor
through the fitted fresh model. This is no historical causal
conclusion about line roles or evidence of a decipherment.

Two exact derived E008 TRAIN passes consumed and closed.
Both under 16 s and 208 MB. No historical archive, protected
data, raw, images, outside input, earlier result payload or retry.
