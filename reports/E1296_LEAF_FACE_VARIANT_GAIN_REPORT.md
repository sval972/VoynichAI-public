# E1296 — The spatial reach of variant evidence remains uncertain

## Plain language

We asked whether similar spellings from older lines on the
target side of a leaf help more than words from its opposite
side. Both models had the same number of donor words of the
right length. They also received the same boundary glyph and
used the same rule for exact repeats. The comparison measured
what one- or two-glyph variants added beyond exact repeats.

Both transcriptions gave a small edge to the target side.
The uncertainty ranges include zero and are wide enough
that the two sides also cannot be called equivalent. The
next useful comparison is whether the opposite side helps
more than an otherwise comparable side from a different
leaf. That can separate a leaf-wide signal from a more
general spelling association.

## Frozen comparison

Freeze `ed4333a6b8`. Both support gates passed. Of the
original 984 ZL and 5,819 IT targets, 750 and 4,572 remained
across 23 and 32 physical groups. The strict face rule
removed 155 and 906 targets. The absence of a same-length
opposite donor removed 79 and 341 more. In each witness
two retained targets had identical donor distributions.

| Contrast, bits per target | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| Same-face BOTH minus EXACT | +.04657 [−.02184, +.11363] | +.05335 [+.01456, +.09671] |
| Opposite-face BOTH minus EXACT | +.02770 [−.03668, +.08581] | +.03653 [+.00522, +.07495] |
| Same minus opposite, primary | +.01887 [−.05221, +.09628] | +.01682 [−.02271, +.04962] |

Means weight physical groups equally. Pooled primary means
were +.01571 and +.01538. Neither directional criterion nor
equivalence passed. The result is `UNRESOLVED`. The inherited
scorer's `preceding` and `following` output slots hold SAME
and OPPOSITE. The comparison matches donor counts, but the
pools still differ in line placement and can differ in topic.
No language, historical cause, or intermediate breakthrough
follows.

Six owned checks and both metadata preflights passed.
Producer 19.49 s, independent audit 22.84 s. Four derived
TRAIN frame and twelve archive passes closed. See
[the protocol](../experiments/E1296_LEAF_FACE_VARIANT_GAIN_PROTOCOL.md)
and the closure.
