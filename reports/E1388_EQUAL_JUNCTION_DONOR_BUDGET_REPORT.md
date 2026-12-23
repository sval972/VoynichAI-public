# E1388 — The Currier B advantage survives equal training counts

Cycle 63 block 3. `RETAINED`. Independent audit passed.

## Plain-language account

Earlier work found that a model trained on Currier B predicted B's word-boundary
pairings better than a model trained on Currier A. B had more examples to learn
from. We repeated the comparison on the same 2,314 choices, giving each model
the same number of training examples at each line role. We repeated the
sampling 32 times and averaged the scores so no one draw drove the result.

B's advantage shrank but survived in both transcriptions. More training
examples helped B, and the raw count difference could not explain the whole
advantage for these fits. The two sets of examples still come from different
manuscript groups and can cover different glyph combinations. The next test
should ask whether a cohort-specific interaction helps predict an actual
opening glyph when the model is given the previous ending and has to consider
the entire alphabet, with the same receiving glyph-frequency baseline for
each rival.

## Frozen evidence

The same A and B donor budgets were enforced separately by query fold and
line role. A was smaller in every cell, so its fit remained unchanged. Total
events per donor ranged from 633 to 1,050 in ZL and 1,598 to 2,808 in IT. The
evaluation retained 573 ZL choices in 15 groups and 1,741 IT choices in 16
groups. The supplied alternatives have the same glyph inventories and compact
q/y outcomes as in E1387.

| Equal-group bits per choice | ZL [range] | IT [range] |
| --- | ---: | ---: |
| Full B minus full A | +.187196 [.079596, .297307] | +.099580 [.043941, .147692] |
| Balanced B minus balanced A | +.140069 [.034531, .244684] | +.065389 [.015727, .110421] |
| Full B minus balanced B | +.047128 [.027618, .065368] | +.034191 [.021205, .046991] |
| Balanced A minus full A | 0 [0, 0] | 0 [0, 0] |

The balanced mean exceeded .02 and had a positive lower range in both views.
The 32 balanced point estimates range from .088286 to .209069 in ZL and .030845
to .104232 in IT. Group resampling ranges condition on the 32 fixed donor
draws. Full-fit means reproduce E1387. Their ranges here use the new paired
draws for the decomposition. The point premium retained about 75% in ZL and
66% in IT. This establishes a contrast for these fixed predictive laws on
reused TRAIN groups. It leaves the effects of donor composition, glyph
coverage, and historical mechanism unresolved. It falls short of an
intermediate breakthrough.

## Verification and closure

The producer sorted sample ranks and the auditor reconstructed the same
selected events using a heap. They recovered the full original donor tables,
verified the exact original swap probabilities, and checked the budget and
score partition for each group. Retain all sample digests and replicate group
scores. Both phase-specific derived TRAIN passes are closed under `4b5d6de13c`.
