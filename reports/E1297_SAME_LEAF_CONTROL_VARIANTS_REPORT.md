# E1297 — Opposite-face gain is unresolved against a different leaf

## Plain language

We compared words on the opposite side of a target's leaf
with words from another leaf. For each target the other side
matched the donor count, word length, side of the manuscript
and recorded annotation categories. Both rules received the
same target boundary glyph. The comparison measured the
extra predictive value of similar spellings beyond exact
repeats.

The average across leaves favored the different-leaf control
in ZL and the same-leaf side in IT. Both uncertainty ranges
include zero. When every target receives equal weight, the
same-leaf side has a small edge in both. The study leaves
the spatial extent unresolved. A distinct next question is
whether the variants that help prediction tend to change
the first or last glyph, after accounting for ordinary
spelling and exact repeats.

## Frozen results

Freeze `93cf3f1df5`. The metadata pass reconciled 11,039
records. Both target support gates passed. Of E1296's 750
ZL and 4,572 IT targets, 395 and 2,570 had an eligible
control, across 13 and 20 physical groups. The remaining
355 and 2,002 had no eligible control. ZL used 27 distinct
control faces and IT used 34.

| Contrast, bits per target | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| Same-leaf BOTH minus EXACT | +.01338 [−.06425, +.07905] | +.04410 [−.00060, +.10171] |
| Different-leaf BOTH minus EXACT | +.13127 [+.02809, +.25627] | +.02230 [−.02426, +.06984] |
| Same minus different leaf, primary | −.11788 [−.29666, +.03075] | +.02180 [−.01773, +.07012] |

Primary means weight physical target groups equally. Pooled
primary differences were +.01285 and +.00777. The discrepancy
between group and pooled means limits generalization, especially
in ZL. The ranges condition on the selected donors, which
can be reused across target groups. The recorded categories
help define a control and cannot establish a writing hand,
language, topic or cause. No directional or equivalence rule
passed. The result is `UNRESOLVED`, with no intermediate
breakthrough.

Nine owned checks and both metadata preflights passed.
Producer 13.82 s, independent audit 16.60 s. Four frame,
twelve archive and two TRAIN metadata passes closed.
Inherited scorer keys `preceding` and `following` hold the
same-leaf and different-leaf controls. See
[the protocol](../experiments/E1297_SAME_LEAF_CONTROL_VARIANTS_PROTOCOL.md)
and the closure.
