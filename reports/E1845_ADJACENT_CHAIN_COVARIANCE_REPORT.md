# E1845 — Neighboring spelling similarities do not resolve first-order dependence

## In plain language

We compared words immediately before and after the same
middle word. A simple neighbor-to-neighbor process should
make the two similarities independent once the page,
middle spelling and roles are fixed. A line-wide pattern
could make both neighbors similar or dissimilar together.

The data show no reliable joint direction. Both ZL maps
have negative point estimates and both IT maps are close
to zero. There were too few cases to decide whether
matching both neighbors' widths changes this conclusion.
An exact repeat after one intervening word can still
occur without a detectable change in average similarity.
That is the next test.

## Frozen evidence

**ADJACENT_CHAIN_OPEN**. All primary views meet support.
ZL supplies 3,636 original triples, with 56 repeats
within a matching line cell removed. IT supplies 9,526
and removes 182.

| View | Informative triples / groups | Paired minus off-diagonal product [range] |
| --- | ---: | ---: |
| ZL EVA | 583 / 19 | −.00957 [−.03568,+.00793] |
| ZL STA1 | 546 / 17 | −.00805 [−.03865,+.01282] |
| IT EVA | 2,312 / 36 | +.00073 [−.01671,+.01693] |
| IT STA1 | 2,274 / 35 | +.00071 [−.01977,+.01736] |

All primary ranges cross zero. The exact endpoint-width
sensitivity has only 2 ZL and 24–26 IT informative
triples, all unassessable. This result does not establish
conditional independence or distinguish a historical
mechanism.

## Audit and closure

AUDIT_PASS, maximum delta 1.39e-17. Both exact E008
TRAIN passes closed. Preserved two invented-only failures,
a checkpoint naming collision and a fixture that did not
exercise duplicate same-line centers. Both corrected
and qualified before freeze. No raw, protected, images
or outside reads. Freeze affb2d1748be6785e83bb51c5d33cce24434bdb3.
[Protocol](../experiments/E1845_ADJACENT_CHAIN_COVARIANCE_PROTOCOL.md)
and closure.
