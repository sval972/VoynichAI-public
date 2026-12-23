# E1787 — Near-neighbor words at fixed line inventories

## In plain language

Earlier training results found more one-edit word pairs across lines
than a model based on exact copies could generate. Here we asked a
different question. If a line keeps the same words, do words that
differ by one edit end up next to each other unusually often?

We shuffled eligible words within their own line and spelling class
while retaining their recorded slots and gaps. Near matches were
slightly less common in the actual order in all four comparisons, but
each difference was well within the range of shuffled orders. The
test leaves local ordering unresolved. A separate direction test
could ask whether the order of an already adjacent pair is predictable.

## Frozen result

The primary sample comprises line cells with positive conditional edit
variance. Each row passed its minimum support gate.

| Reading and units | Groups | Adjacent pairs / exact / one edit | Observed | Expected | Residual | Group bootstrap | Deletion range | Conditional tail |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: |
| ZL EVA | 28 | 625 / 21 / 95 | .179948 | .183016 | −.003068 | [−.047165, +.042570] | [−.013763, +.009164] | .9070 |
| ZL STA1 | 31 | 683 / 22 / 101 | .175463 | .200402 | −.024939 | [−.078960, +.026662] | [−.035295, −.014660] | .4405 |
| IT EVA | 38 | 1678 / 43 / 245 | .163752 | .174369 | −.010616 | [−.050153, +.028724] | [−.018625, −.001894] | .6685 |
| IT STA1 | 40 | 1850 / 52 / 278 | .188184 | .211166 | −.022982 | [−.065313, +.017284] | [−.030897, −.015024] | .3885 |

All four bootstrap intervals cross zero, and no conditional tail
meets .01. The four positive exact-repeat residuals range from .0056
to .0111 and are descriptive. Conditioning on observed line contents
can conceal effects that determine which words enter the line. These
related transcriptions and this familiar-word TRAIN cohort provide no
independent confirmation or language evidence.

The independent auditor passed with maximum arithmetic delta
2.08e−17. Producer and audit took 4.33 and 11.59 seconds,
respectively, with peak working sets below 119 MB. Both derived
TRAIN passes are closed. [Frozen protocol](../experiments/E1787_FIXED_LINE_ADJACENT_EDIT_PROTOCOL.md)
and source and artifact closure.
