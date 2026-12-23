# E1209 — The supplied line inventory accounts for most of the repeat gap

## Plain language

The spelling model predicted too few exact repeats at both short distances.
We gave a reference the actual words on each line and calculated how many
repeats would occur if they were placed in random order. A stricter reference
also kept the first and last glyphs at every position, preserving the recorded
glyph pairs at all junctions.

The word inventory accounted for most of the original gap in both
transcriptions. After also fixing endpoint glyphs, the remaining repeat excess
was uncertain. This points to a useful next question: can a model predict
recurrence through a shared word preference within the line, without being
given the actual inventory? The conditional calculation does not explain how
the words were chosen or establish that order has no effect.

## Exact reference and results

Freeze `6e7b34ea15`. Same 2,137 lines and 3,577 ZL / 8,832 IT matched targets
per lag. The primary support gate passed with 121 mutable opportunities in 19
ZL groups and 251 in 25 IT groups. Deterministic cases stay in all denominators.

| Witness and lag | Observed | E1208 no-copy | Inventory given | Inventory and endpoints given |
| --- | ---: | ---: | ---: | ---: |
| ZL adjacent | 42 | 16.703 | 36.742 | 34.567 |
| ZL two-back | 44 | 12.884 | 36.742 | 42.700 |
| IT adjacent | 93 | 36.040 | 92.220 | 81.333 |
| IT two-back | 108 | 32.583 | 92.220 | 106.567 |

Across both lags the supplied inventory fills about 78% of the pooled gap in
ZL and 87% in IT. With endpoints fixed the fractions are about 85% and 90%.
These are signed arithmetic decompositions of the pooled counts, not causal
shares. The primary equal-leaf combined residual is .009380 repeats per line
in ZL [−.002758, .024992] and .005295 in IT [−.002055, .012855]. Neither joint
directional criterion nor the equivalence criterion passed. `UNRESOLVED`.

Six source-free checks passed. The independent audit counted labeled pairs
instead of using the multiplicity formula and checked every result and
paired draw. Producer 3.059 s, auditor 3.327 s. Four exact TRAIN frame and
four numeric passes closed. No raw, historical or protected input opened.
This conditional reference does not assign probabilities to the inventories
or endpoints. No language or certified breakthrough follows. See
[the protocol](../experiments/E1209_INVENTORY_ORDER_REPEAT_PROTOCOL.md),
results and
exposure closure.
