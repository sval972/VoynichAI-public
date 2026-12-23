_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1347 — Both group vocabulary and line concentration contribute to the repeat shortfall

4 November 2026. Cycle 55 block 2. Freeze `07ed2ffc74`.
Both models `BOTH_INVENTORY_DEFICITS`. Independent `AUDIT_PASS`.

## Plain-language account

Two free-generation models produced too few neighboring word repeats.
The previous experiment traced that shortfall to which words appeared
on a line. We asked whether the models simply generated word pools
with too few repeats across a physical group, or whether they also
failed to concentrate repeated spellings on the same line.

We kept every slot's length and calculated how many repeats would
occur if words of that length were drawn from the physical group's
pool. That reference predicted fewer repeats in the generated
material than in Voynich. The lines themselves also mattered.
Voynich's actual line inventories predict more repeats than their
group pools do. The generated line inventories show much less of
that increase. Both deficits met the preset criteria for both
models and both readings.

The group comparison has two parts. The models generated word
frequencies that gave fewer matches at a fixed length, and length
patterns that gave fewer chances for those matches at adjacent
slots. Both contributed. This narrows what a better generator must
explain. The reference is given each corpus's own vocabulary and
lengths. It does not identify the process that produced them or
certify an intermediate breakthrough.

Next screen a production model with separate group and line
dependence and a shared single-word base. It must make joint
predictions about both inventory deficits. Check E1133's fixed
whole-word caches, E1210/E1211's single recurring word and E1174's
character-row study before selecting it. A distinct proposal must
control one-word marginals and use no actual target vocabulary.

## Frozen evidence

All rates are per 1,000 tail adjacent pairs, including unequal
lengths. Physical groups have equal weight. Generated cells show
the median and central 95% range of all 39 cohorts.

| Reading and condition | Line inventory | Group pool | Line concentration |
| --- | ---: | ---: | ---: |
| ZL observed | 12.260 | 8.902 | 3.358 |
| ZL RESET | 4.451 [2.967, 8.282] | 4.557 [3.872, 6.681] | −.423 [−1.474, 1.239] |
| ZL CONTINUOUS | 4.852 [3.945, 7.461] | 5.108 [4.313, 7.875] | −.188 [−1.473, 1.208] |
| IT observed | 11.202 | 8.828 | 2.374 |
| IT RESET | 4.475 [3.797, 5.570] | 4.464 [3.991, 5.225] | −.023 [−.767, .983] |
| IT CONTINUOUS | 4.879 [4.114, 5.457] | 5.092 [4.478, 6.044] | −.301 [−1.121, .381] |

The line inventory equals group pool plus line concentration for
each cohort. The separate medians in the table need not sum.

The following values are means across cohorts of the exact
observed-minus-generated group pool decomposition. They are
descriptive and separate word frequencies from slot geometry
only where both inventories support the length bucket.

| Reading and model | Vocabulary | Length geometry | Nonoverlap |
| --- | ---: | ---: | ---: |
| ZL RESET | 1.985 | 2.583 | −.472 |
| ZL CONTINUOUS | 1.612 | 2.434 | −.560 |
| IT RESET | 2.983 | 1.469 | −.164 |
| IT CONTINUOUS | 2.438 | 1.432 | −.156 |

## Verification and closure

All 58 focused checks passed. The audit verified the E1346 group
counts and line-inventory rates, calculated the group match
probabilities by counting unordered pairs, and reproduced each
exact decomposition and finite cohort result. Both numeric
packets are byte-identical at 526,429 bytes each. They retain all
2,257 observed lines, 176,046 accepted generated lines and 46,335
rejected-attempt counts. Producer and audit took 19.95 and 19.38
seconds. Four derived TRAIN passes, 1,560 generated checkpoint
was 50% used and 50% remaining. The secondary window was unavailable.
