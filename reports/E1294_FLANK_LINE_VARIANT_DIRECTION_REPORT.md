# E1294 — The direction of line-level variant gain differs by witness

## Plain language

We asked whether spelling variants on the line before a word
predict it better than variants on the line after it. The
comparison used the same middle-line targets and equal numbers
of donor words of the right length on each side. It measured
the extra prediction from one- or two-glyph variants after
accounting for exact repeats.

The preceding line had an advantage in the ZL transcription.
In IT the difference was small and uncertain. The registered
test required agreement in both, so the direction remains
unresolved. The two transcriptions cover very different sets
of audited chains. A comparison on shared chains can test
whether that coverage difference accounts for the disagreement.

## Frozen results

Freeze `b2a0f25e0d`. Reproduced 221/1,059 links and 70/744
triples in ZL/IT. The support gate passed with 335 targets
in 23 groups and 4,024 targets in 40 groups. Donor
distributions differed for 320 and 3,909 of those targets.

| Contrast, bits per target | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| Preceding-line BOTH minus EXACT | +.10008 [+.02093, +.19693] | +.03927 [+.00548, +.06966] |
| Following-line BOTH minus EXACT | −.01459 [−.07544, +.04900] | +.03381 [−.01012, +.06793] |
| Preceding minus following, primary | +.11467 [+.00313, +.24355] | +.00546 [−.04297, +.05538] |

The means weight physical groups equally. Pooled primary
differences were +.04551 and +.00409. Neither joint
direction nor joint equivalence cleared the gate. The
registered outcome is `UNRESOLVED`. Following lines were
retrospective controls. The geometry describes transcribed
layout and does not establish historical writing order.
No intermediate breakthrough or reading follows.

Six owned checks and both metadata preflights passed.
Producer 8.76 s, independent audit 9.38 s. Four derived
TRAIN frame and twelve numeric archive passes closed.
See [the protocol](../experiments/E1294_FLANK_LINE_VARIANT_DIRECTION_PROTOCOL.md)
and the closure.
