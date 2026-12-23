# E1651 — Supplied stretch geometry explains much of the rare i/e co-presence

## Plain-language account

Most words have no consecutive i/e stretch or only one
uniform stretch. We kept every stretch's location and
length and hid which sign fills each uniform one. For words
with separated stretches, we compared independent choices
from nearby signs with choices that favor agreement or
alternation across the word.

The three rules are hard to separate on those words. On
the entire supplied geometry, independent local choices
predict about 9–12 mixed words per 1,000, close to the
observed 8–11. This is much closer than the earlier spelling
models that had to generate the geometry. The conditional
comparison supplies the number, widths and locations of the
stretches and the presence of heterogeneous stretches. It
does not show how the manuscript generates those features.
Next test a model that must predict the occupied positions.

## Frozen evidence

| View | No stretch | One uniform | Separated uniform | Heterogeneous | Mixed among separated |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL EVA | 2,028 | 2,798 | 172 | 2 | 87 |
| IT EVA | 5,339 | 6,966 | 369 | 2 | 169 |

Both primary gates pass, on 172 and 369 words in 26 and 30
groups. These groups receive equal weight. SHARED minus
RESET complete-mask gains are +.00110 [−.06798,.04851] and
+.05008 [−.00238,.10013] bits. SHARED beats ALTERNATE in IT
but the ZL range crosses zero. No registered winner.

On the eligible words, observed mixed rates are .43834 and
.33308. RESET predicts .48132 and .44483. SHARED predicts
.42564 and .38918, missing the IT five-point rule. ALTERNATE
also fails the joint criterion. Sharp minima under arbitrary
dependence at the same marginals are .41769 and .38123.
The IT point gap .04815 misses .05 and its range crosses
zero. The original lower-bound criterion does not pass.

With actual geometry supplied, group-balanced full mixed
rates per 1,000 are 11.256/7.633 observed, 11.768/9.486
RESET, 10.332/8.465 SHARED and 12.944/10.126 ALTERNATE.
These full rates dilute uncertainty in the separated-stretch
cohort and remain conditional. No physical letter, language,
meaning or certified intermediate breakthrough.

All geometry, exact mask probabilities and conditional rates
agree. Maximum audit difference 1.111e-16. Producer 2.92 s
and auditor 2.67 s, below 105 MB. Both derived TRAIN passes
closed. No protected, raw, image or outside input. See the
[protocol](../experiments/E1651_SIGN_STRETCH_GEOMETRY_PROTOCOL.md)
and closure.
