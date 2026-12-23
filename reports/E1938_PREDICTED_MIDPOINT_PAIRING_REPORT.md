# E1938 - Learned midpoint pairings help and leave a recurrence gap

## In plain language

We gave both models the actual word halves used on each
page and hid the way they were paired. One moved halves
freely. The other favored two-sign joins commonly seen in
other groups. The second model predicted the recorded
arrangements better and came much closer to the page's
actual counts of midpoint joins. It also produced more
exact and one-sign near repeats. Both rates still missed
the full prespecified tests. The remaining question is
whether pairing preferences learned from other lines on
the same page supply useful additional information.

## Frozen predictive evidence

| Witness and orientation | JOIN over FREE, bits per slot | Reduction in midpoint-table discrepancy |
|---|---:|---:|
| ZL, heads fixed | +.340 [.282,.400] | .153 [.135,.170] |
| ZL, tails fixed | +.317 [.240,.392] | .159 [.142,.174] |
| IT, heads fixed | +.531 [.470,.587] | .225 [.210,.240] |
| IT, tails fixed | +.514 [.452,.575] | .223 [.209,.237] |

Both predictive rules hold through every group deletion.
Support spans 4,835/4,818 slots in 43 ZL groups and
13,154/13,224 slots in 45 IT groups. All original slots,
including fixed one-sign cases, are retained. The table
discrepancy is the fraction of slots that would need a
changed join to reconcile the generated and recorded
page tables by width and role.

| Witness and orientation | Exact FREE | Exact JOIN | Near FREE | Near JOIN |
|---|---:|---:|---:|---:|
| ZL, heads fixed | 4.586 | 6.468 | 56.313 | 60.638 |
| ZL, tails fixed | 4.031 | 5.503 | 60.974 | 69.694 |
| IT, heads fixed | 3.816 | 6.124 | 62.012 | 70.702 |
| IT, tails fixed | 3.639 | 5.863 | 64.018 | 73.002 |

Exact rates per thousand all-width cross-line opportunities
on a literal page, near rates per thousand same-width pairs.
The recorded exact rates are 7.476 and 7.555. The near rates
are 71.938 and 77.828. Every JOIN point is closer than FREE.
Generated JOIN exact deficits run 1.008–1.972 per thousand.
Near deficits run 2.244–11.301. The complete group ranges and
deletions remain outside joint calibration. Score and table
gains therefore leave the frozen result
PREDICTED_MIDPOINT_PAIRING_OPEN.

## Verification and limits

Freeze f935ee61498a8592341904d2f0668a530b024004.
All 13,908 generated page identity hashes, original counts,
opportunities and stocks are reconciled. The independent
rational and numeric paths agree to 2.28e-13. The local phases
took 47.77 and 48.84 seconds below 99 MiB. The earlier
successful qualification and its code are preserved. Before
the final freeze, fixed singletons were included in every
slot denominator and the duplicate normalization fixture
was strengthened. Both exact TRAIN passes are closed.
No protected, outside, image, raw or other witness access.

This compares two allocation laws with the actual page's
half inventories, widths, roles and positions supplied. The
main score is normalized given the sampled slot order, which
does not describe historical sequence. The pair readouts
condition on 19 fixed simulated cohorts and adapted TRAIN.
The result does not establish word meanings, an orthography
or a certified intermediate breakthrough.

Next test the value of joint midpoint associations learned
from other lines on the same literal page. Give the two
local rivals the same single-side counts and hold their
evaluation lines out of the fit.
[Protocol](../experiments/E1938_PREDICTED_MIDPOINT_PAIRING_PROTOCOL.md) |
Closure.
