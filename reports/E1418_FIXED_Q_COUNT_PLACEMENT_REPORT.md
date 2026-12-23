# E1418 — Local q placement remains unresolved at a fixed count

4 November 2026. Cycle 69 block 3. Freeze `f8feedc17b`.
UNRESOLVED. Independent AUDIT_PASS.

## Plain-language account

We supplied the number of `q` openings on each line and asked
where they appear. The common forecast knew the immediate
junction, word length and broad position. One rival made adjacent
`q` openings twice as likely in its unnormalized weights.
Another penalized them by the same factor. All three forecasts
were normalized over arrangements with the same count.

Neither rival consistently improved the forecast across the two
transcriptions. The observed pair totals were slightly below the
common forecast in ZL and further below in IT. However, IT groups
contributed unevenly, and weighting all lines equally gave a
different comparison from giving each physical group equal weight.
Neither weighting supports a clear joint placement result.

The next test can split the earlier shared-state score into the
part that predicts the number of `q` openings and the part that
predicts their positions given that number. That would locate the
source of the small gain without choosing a different state strength.

## Evidence

Scores are equal-physical-group bits per variable line with paired
resampling ranges. A line was variable if it had at least two
`q` openings and at least one other opening.

| Witness | Variable lines / groups | Attraction minus base | Avoidance minus base | Attraction minus avoidance |
|---|---:|---:|---:|---:|
| ZL | 175 / 22 | −.070372 [−.178117, .048351] | −.093571 [−.221920, .020966] | +.023199 [−.197546, .267512] |
| IT | 410 / 31 | +.010344 [−.103126, .139122] | −.175931 [−.312777, −.057231] | +.186275 [−.047167, .450764] |

Both support gates passed. ZL had 130 observed adjacent pairs
against 132.217 expected. IT had 251 against 271.013. Those
counts weight all lines equally. Pooled attraction-minus-base
scores were −.101636 ZL and −.138324 IT. Pooled avoidance-minus-
base scores were −.071989 and −.035040. The estimates meet
neither the joint gain nor the small-gap rule. This conditional
test leaves other interaction strengths and layout effects open
and falls short of an intermediate breakthrough.

## Verification

The forward probability calculation and backward exact odds
calculation agreed. Owned fixtures checked normalization and
proved that a common odds multiplier cancels at fixed count.
All 2,257 line identities were retained. Six sealed TRAIN passes
are closed.
