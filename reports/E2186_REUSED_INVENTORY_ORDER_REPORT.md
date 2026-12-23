# E2186. Longer sign history helps predict both the inventory and the order inside unfamiliar words

## Plain-language summary

Two spelling models received each word's length, first and
last two signs, position in the line, and whether the spelling
had appeared in the training vocabulary. Both used the same
position preferences and rule for continuing a word. One used
two previous signs to predict the next sign, and the other
used one. We tested the models on a different set of folios
that had already been studied before this experiment.

The longer history helped both predict which signs a word
contains and predict their order once the sign counts were
supplied. The inventory accounted for about 83% of the
unfamiliar-word gain in ZL and 78% in IT. The remaining order
gain was clear in both transcriptions. It also persisted in
the companion with neither i nor e free to move. A model
that only improves the list of signs misses part of the
observed advantage. The test follows the two models'
spelling probabilities and supplies no word meanings or
independent confirmation. Next test whether the placement of
the documented groups specifically accounts for part of this
order gain.

## Frozen evidence

All three components use identical assessed words within each
panel. Complete minus order equals log probability of the
middle inventory, since all three are conditional on the same
fixed width, two edge pairs, original role and train vocabulary
class. The models predict only spelling and share the same
training data, role-specific position factor and longer
continuation. The numbers below are longer-minus-shorter bits
per informative word, with equal physical group weighting.
The intervals are fixed-fit 2,000-group-resample ranges.

| View and panel | Words / groups | Complete | Inventory | Order given inventory |
| --- | ---: | --- | --- | --- |
| ZL unfamiliar | 378 / 17 | +1.096 [0.807, 1.394] | +0.908 [0.625, 1.185] | +0.188 [0.072, 0.304] |
| IT unfamiliar | 693 / 17 | +1.427 [1.038, 1.810] | +1.120 [0.809, 1.434] | +0.307 [0.147, 0.481] |
| ZL full | 454 / 17 | +1.015 [0.704, 1.352] | +0.803 [0.547, 1.054] | +0.212 [0.051, 0.358] |
| IT full | 931 / 17 | +1.244 [0.828, 1.657] | +0.998 [0.743, 1.260] | +0.245 [0.034, 0.435] |
| ZL no free i/e | 181 / 17 | +0.955 [0.564, 1.377] | +0.663 [0.410, 0.926] | +0.292 [0.052, 0.545] |
| IT no free i/e | 379 / 17 | +1.293 [0.839, 1.772] | +0.923 [0.652, 1.192] | +0.370 [0.046, 0.693] |

Every table entry passes the registered .02-bit guard and all
physical-group deletions. The least favorable unfamiliar
order deletions are +.159 and +.256 bits. ZL familiar
has 76 words in 13 groups and misses 100 words. IT familiar
has 238 in 16 groups. Its inventory gain +.517
[+.184, +.915] passes, with complete +.359 and order
−.158 both open. Familiar companions leave these particular
results unresolved. The original cap censors two and eight
words before membership selection. The rosters also preserve
1,037/2,948 short, 78/185 invariant and 451/1,058
membership-conditioned singleton slots.

The result extends E2110's joint unfamiliar finding to
the documented reused groups. E2107 measured a whole-middle
gain with separate information and continued-sign effects.
E2186 fixes that information and splits the result into
which signs occur and their order. The transcriptions read
the same manuscript and the reuse has a long exposure
history. The group ranges omit model fitting and adaptive
selection uncertainty. This is a verified intermediate
structural constraint without a certified intermediate
breakthrough, established mechanism, language or reading.

## Verification and custody

Classify REUSED_UNFAMILIAR_INVENTORY_AND_ORDER_GAIN. Each
phase seals both original full strict TRAIN fits, stock and
tables before either reused open. There are 307 ZL and 702
IT eligible lines, 2,022 and 5,130 projected positions and
32 and 33 represented sides, each subset of the same 34
authorized sides. All 17 physical groups contribute.
The independent result verification rebuilds counts,
intervals, deletions and the exact per-model log decomposition
from aggregates and checks journals, role totals, both fits
and checksums. The audit delta is 2.274 × 10⁻¹³. The
producer and auditor take 5.889 and 5.568 seconds.

All six exact passes are consumed and closed. The earlier
source-free verification check overlooked the extra start
and stop entries in the numerical tables. It is preserved
along with the corrected verification of the same invented
outputs. All 84 shared tests pass. No native retry or
scope expansion occurred. The independent next TRAIN
question was recorded before either reused open.

[Protocol](../experiments/E2186_REUSED_INVENTORY_ORDER_PROTOCOL.md) ·
Closure
