# E1432 — Separate neighbors make gallows context transfer worse

4 November 2026. Cycle 72 block 2. Freeze `d349699d4b`.
UNRESOLVED under the original transfer and form-specific rules.
Independent AUDIT_PASS.

## Plain-language account

The previous test learned a preference for each exact pair of
neighbors around a gallows glyph. Here we used the same examples
but learned the left and right preferences separately, then
combined them. This was meant to help when exact pairs were rare.

Learning from the other form scored worse than ignoring neighbors
in all four comparisons on average. The ranges were wholly
negative in three. The same-form forecast still did not reliably
beat the frequency-only forecast. The result constrains this
method of transferring context. It does not establish that
standalone and grouped gallows behave as unrelated signs.

Combining separate cues can count correlated evidence twice.
The next candidate can score each neighbor alone to see whether
one side drives the loss or whether it emerges only when the
cues are combined.

## Evidence

Equal-physical-group bits per target with paired resampling ranges:

| Witness and form | Cross minus marginal | Own minus marginal | Own minus cross | Separable cross minus joint cross |
|---|---:|---:|---:|---:|
| ZL standalone | −.077929 [−.143609, −.022348] | −.033892 [−.087381, .017921] | +.044036 [−.027235, .123075] | −.058663 [−.106194, −.017601] |
| ZL grouped | −.186394 [−.300793, −.087136] | −.079460 [−.243566, .061084] | +.106933 [−.077236, .278022] | −.154644 [−.232030, −.079084] |
| IT standalone | −.080437 [−.122883, −.038973] | +.031654 [−.015096, .081564] | +.112091 [.058234, .163514] | −.063079 [−.095313, −.030643] |
| IT grouped | −.045899 [−.113969, .020838] | +.036813 [−.041087, .113287] | +.082712 [−.003876, .165261] | −.046633 [−.101146, .005512] |

All 10,091 targets and original support gates were retained.
The matched donor counts and target marginals were unchanged.
Neither transfer nor form specificity met its joint criterion.
This result comes from related transcriptions of reused training
folios and falls short of an intermediate breakthrough.

## Verification

The producer and auditor rebuilt all original donor samples,
reproduced every frozen E1431 score, verified the separate
counts and normalization, and agreed on the new scores.
All 2,257 line identities were retained. Six sealed TRAIN
passes are closed.
