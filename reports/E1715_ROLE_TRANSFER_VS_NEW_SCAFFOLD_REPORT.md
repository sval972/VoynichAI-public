# E1715 — Scaffolds transfer across line roles, with complete-word novelty unresolved

## In plain language

Two models had the same chance of picking a pattern that was
unfamiliar in the current line position. One generated all such
patterns in the same way. The other could reuse a pattern already
known from a different position. Separating that transfer from
genuinely new patterns improves forecasts for both i and e.

The transfer model reproduces the rates of the three kinds of
spelling pattern in both transcriptions. It still generates too
many unfamiliar complete words. It also gets worse forecasts on
patterns absent from every fitting position. Next ask whether
the useful spelling component improves a model that must decide
for itself which words contain the target kind of run.

## Frozen evidence

ROLE_TRANSFER_ADVANTAGE for i and e, no joint generator.
AUDIT_PASS maximum 7.105e−15. Equal-group score gains below
are complete-word bits on the role-unseen panels. Both laws
hold the fresh role-unseen mass and all duration and memory
parameters equal. All score supports pass.

| Sign | Witness | Role-unseen words | Cross-role words | THREE − TWO [range] |
| --- | --- | ---: | ---: | ---: |
| i | ZL | 246 | 41 | +0.97506 [0.18498,1.95853] |
| i | IT | 494 | 85 | +1.57442 [0.59743,2.78306] |
| e | ZL | 566 | 128 | +0.56212 [0.08207,1.10671] |
| e | IT | 998 | 206 | +0.57230 [0.22400,0.98305] |

The full-view gains are +.37105/.55357 for i and
+.24250/.11421 for e. Globally new scaffolds lose .38241/.34412
bits for i and .12884/.14249 for e under the split, with all
ranges negative. THREE passes role-unseen, cross-role and
globally new rates in all views. TWO misses cross-role and
globally new in both i views. The original six whole-word
generation criteria remain joint and separate.

| Sign | Witness | Observed unfamiliar word rate | THREE median |
| --- | --- | ---: | ---: |
| i | ZL | 0.29890 | 0.35756 |
| i | IT | 0.19991 | 0.31565 |
| e | ZL | 0.26427 | 0.35865 |
| e | IT | 0.24450 | 0.30696 |

The finite draw ranges miss unfamiliar complete words even
when a point gap is below .05. i IT also misses closest-pair
repeat and stretch rates. The shared simulated word widths
from CLOCK are reproduced exactly in each phase. Leave-one-
physical-group calibration makes training volume closer to
the target scope, without removing all coverage differences.

Two exact TRAIN passes closed, under 20 seconds and 99 MB
per phase. No raw, images, protected, outside data, old result
payload or retry. Conditional typed prediction gives no
physical unit, chronology, language or meaning. No certified
intermediate breakthrough.
[Protocol](../experiments/E1715_ROLE_TRANSFER_VS_NEW_SCAFFOLD_PROTOCOL.md)
and closure.
