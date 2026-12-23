# E1431 — Context transfer between standalone and grouped gallows remains unresolved

4 November 2026. Cycle 72 block 1. Freeze `aced44c337`.
UNRESOLVED. Independent AUDIT_PASS.

## Plain-language account

We tested whether the same neighboring signs predict which gallows
glyph appears alone and which appears inside a three-character
`c…h` group. We gave every forecast the overall identity
frequencies of the target form. We then compared learning local
preferences from that same form, learning them from the other
form, or ignoring the neighbors.

Learning from the other form did not reliably improve the forecast.
Learning from the same form scored better than transfer on average
in every comparison, but each uncertainty range included zero.
The test therefore leaves both a shared component and a
form-specific explanation open. It falls short of an intermediate
breakthrough.

The next candidate can let the two neighbors contribute separate
evidence. That tests a simpler context rule with the same donor
samples, and reduces the need for repeated exact neighbor pairs.

## Evidence

Equal-physical-group bits per target with paired resampling ranges:

| Witness and target form | Targets | Cross minus marginal | Own minus marginal | Own minus cross |
|---|---:|---:|---:|---:|
| ZL standalone | 2,764 | −.019266 [−.044493, .004230] | −.007645 [−.040614, .026078] | +.011621 [−.024110, .046692] |
| ZL grouped | 295 | −.031750 [−.074796, .008224] | +.016323 [−.068360, .091972] | +.048074 [−.029924, .126906] |
| IT standalone | 6,348 | −.017358 [−.034613, −.000522] | +.017353 [−.017187, .050883] | +.034711 [−.008093, .072667] |
| IT grouped | 684 | +.000734 [−.032488, .030727] | +.047453 [−.023365, .112146] | +.046719 [−.018524, .108767] |

All support gates passed. The counts of targets with at least
three examples for both forms in their fitting context were
874 and 89 in ZL, and 2,399 and 311 in IT. Sparse targets
remained in the score. The parser excluded nine ZL and 105 IT
lines with at least one ungroupable word. The models condition
on an operational grouping and word position. The result does
not establish how signs were written or read.

## Verification

Direct and regex segmentation, sorted and heap donor sampling,
and floating and exact probabilities agreed. Owned fixtures
checked context masking and normalization. All 2,257 line
identities and 10,091 scored targets are retained. Four sealed
derived TRAIN passes are closed.
