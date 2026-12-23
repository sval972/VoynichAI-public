# E2064 — Previous signs hurt both fitted bridge forecasts in IT

## In plain language

Two Voynich passages on the same page can contain the same
middle word. We chose two such passages and supplied the starts
of their following words. The test asked which start followed
which occurrence. Every model knew the exact middle word, the
three word lengths and the original line roles. Two models
also used the last sign of the word before the middle.

The added sign made forecasts worse in both IT readings under
the frozen rule. ZL had too few eligible pairs. The study
compares two specific ways of estimating how signs on opposite
sides of a word interact. It leaves other ways of using context
open. At the next step we will use the documented medieval
expansions to check whether nearby signs can distinguish two
actual readings of the same written form.

## Frozen result

| Witness and units | Queries / groups | Bridge − base | Focal − base | Focal − bridge |
| --- | ---: | ---: | ---: | ---: |
| ZL TYPED | 42 / 11 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE |
| ZL CANONICAL | 42 / 11 | UNASSESSABLE | UNASSESSABLE | UNASSESSABLE |
| IT TYPED | 198 / 21 | −0.03412 [−0.07682, −0.00839] NEGATIVE | −0.03508 [−0.08211, −0.00692] NEGATIVE | UNASSESSABLE |
| IT CANONICAL | 198 / 21 | −0.03427 [−0.07720, −0.00872] NEGATIVE | −0.03526 [−0.07815, −0.00714] NEGATIVE | UNASSESSABLE |

Effects are bits per choice with equal physical-group weighting.
In both IT maps 83 predictions changed in 13 groups when BRIDGE
was compared with BASE. FOCAL changes that many against BASE,
but only 36 in 10 groups against BRIDGE, short of its separate
gate. ZL has 12 responsive pairs in eight groups in the BASE
comparisons. All point log scores are below the equal-choice
score of −1. This diagnostic limits any claim of a good
absolute forecast. The two IT negatives apply to these fitted
laws and supplied layout, not all first-order or contextual
production models. Joint UNASSESSABLE with four informative
negative IT comparisons. TRAIN is adaptively reused, and the
readings and unit maps correlate. No independent intermediate
breakthrough or decipherment follows.

## Verification and disposition

Freeze `9fd0ff28a11ec660047171c2d5ab67184d648c8f`. Byte-identical AUDIT_PASS,
digest `175a13893167c29f4b8518cbc365020ec715c3cd327ca1cb60a09ffe1a686910`, producer 5.125 s and auditor
5.858 s, both under 125 MiB. The independent audit divides
cross-products instead of multiplying normalized weights and
reconstructs fit counts by held-fold subtraction. Output
checks restore all query IDs, both strict rosters, and all
contrasts from their stored score arrays. The initial invented
result stopped at the original output guard and remains
preserved. The final invented test stores each distinct
probability array once, retains every ID, and audits the
normal result path. Both strict E008 TRAIN passes are closed.
No raw, image, protected, historical or external data entered.
[Protocol](../experiments/E2064_REPEATED_FOCAL_BRIDGE_PROTOCOL.md) |
Closure
