# E1287 — The supplied line words account for most of the variant gap

## Plain language

The spelling model expected fewer similar words than we observed within
two positions of each other. We asked how much of that gap depends on
which words the line already contains. We kept every occurrence on its
original line, kept the length of every slot, and calculated the exact
expected count under random assignments of words to slots of the same
length. A similar pair differs at one or two grouped glyph positions.

This comparison recovered about 86% of the combined gap in the ZL
transcription and 85% in IT. The remaining order effect was uncertain
in both. The comparison is given the actual words, so the percentages
describe how much of the gap disappears under this reference. The
process that chose those words remains open. Next test whether a
same-page inventory with the same length layout makes nearly the
same prediction as an inventory confined to one line.

## Registered results

Freeze `70c11a140a`. The support gates passed with 112 of 168
mutable triples in 27 ZL groups and 296 of 416 in 36 IT groups.
All triples, including deterministic ones, stay in the denominator.

| Witness and lag | Observed | Spelling baseline | Fixed line inventory |
| --- | ---: | ---: | ---: |
| ZL one word back | 44 | 27.070 | 42.090 |
| ZL two words back | 45 | 27.205 | 42.090 |
| IT one word back | 93 | 67.418 | 94.423 |
| IT two words back | 105 | 69.818 | 94.423 |

The combined gap was 34.725 in ZL and 60.764 in IT. The inventory
increased expectations by 29.906 and 51.611. The remaining pooled
counts were +4.819 and +9.153. The primary equal-group residual per
pair was +.02391 [−.02330, +.07345] in ZL and +.00478
[−.03037, +.03969] in IT. Neither directional criterion nor the
joint within-margin criterion passed. The result is `UNRESOLVED`.

Four owned tests and both metadata preflights passed. The weighted
type method (0.97 s) and labeled occurrence audit (1.35 s) matched
the exhaustive owned permutation oracle and agreed on all native
results. Four derived TRAIN frame and two numeric archive passes
closed. The witnesses are related TRAIN transcriptions. The
reference changes individual glyph junctions and does not test
why the inventories differ. No intermediate breakthrough or
reading is certified.

See [the protocol](../experiments/E1287_LINE_VARIANT_INVENTORY_PROTOCOL.md)
and the closure.
