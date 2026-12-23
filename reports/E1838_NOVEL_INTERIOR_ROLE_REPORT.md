# E1838 — Interior neighbors do not reliably predict unfamiliar word roles

## In plain language

We asked whether a word that had never appeared in the
fitting groups could reveal its line role. Every model
knew both end signs, both widths and the spelling class.
One model also received roles of words differing at one
interior position. Its control received equally many
other types with the same edges and matched frequencies.

The interior relatives did not reliably improve on the
controls. All three models underestimated how often
unfamiliar words appear at line ends by about eleven
percentage points. That gap motivates a different test.
How many unfamiliar endings could a model explain by
changing only the last sign of a familiar body word?

## Frozen evidence

**UNRESOLVED_NOVEL_INTERIOR_ROLE**. Both support gates
pass. There are 1,244 unfamiliar ZL words in 43 groups
and 2,426 IT words in 45 groups. Matched donors cover
284 and 672 occurrences, spanning 251 and 584 types.
The two donor forecasts differ at the actual role in
152 ZL and 361 IT cases. Unmatched words stay in.

| Reading | Template − edge | Template − control | Template last-role gap |
| --- | ---: | ---: | ---: |
| ZL | −.002920 [−.005732,−.000201] | −.004541 [−.012528,+.001626] | −.112827 |
| IT | +.005660 [+.001481,+.011049] | −.000554 [−.004948,+.003663] | −.106351 |

Gains are equal-group bits per original unfamiliar
word. Neither donor law meets the .015 rule. All laws
fail the interior and final role calibration checks in
both readings. Second-word calibration passes. The
novelty gate excludes forms seen as first words in the
fitting groups, though first words do not train the
role law. No historical morphology or meaning follows.

## Audit and closure

**AUDIT_PASS**, byte-identical. Producer 3.38 seconds,
auditor 3.33 seconds, under 100 MB. Both exact E008
TRAIN passes closed. No raw, protected, images or
outside data. Freeze
`1975c135df48c2092cc10e02752b374c135edf2d`.
[Protocol](../experiments/E1838_NOVEL_INTERIOR_ROLE_PROTOCOL.md)
and closure.
