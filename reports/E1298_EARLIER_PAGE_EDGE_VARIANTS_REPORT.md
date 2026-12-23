# E1298 — First versus last glyph variant gain remains unresolved

## Plain language

We asked whether words from earlier lines on the same page
help more when they differ from the target at its first
glyph or at its last glyph. Both prediction rules gave the
same credit for exact repeats. They also used the same
word lengths, donor words and boundary glyph. Each rule
accounted for the different rates the spelling model
expects at the two ends.

The first-glyph rule improved on exact repeats alone in
both transcriptions. Its advantage over the last-glyph
rule was uncertain. The test leaves the edge preference
open. The next question is whether single substitutions
are enough to account for the earlier-page gain, or
whether words with two changes add further information.

## Frozen comparison

Freeze `487fedf54d`. Both support gates passed. ZL had 984
targets in 31 groups and IT had 5,819 in 41. First-glyph
matches occurred at 222 and 1,917 targets across 23 and 39
groups. Last-glyph matches occurred at 88 and 942 targets
across 18 and 36 groups. The same target can have both
kinds of match through different donor words.

| Contrast, bits per target | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| FIRST minus LAST, primary | +.02380 [−.00294, +.06338] | +.00256 [−.00766, +.01291] |
| FIRST minus EXACT | +.02967 [+.00383, +.06922] | +.01374 [+.00148, +.02847] |
| LAST minus EXACT | +.00587 [−.00237, +.01690] | +.01118 [+.00449, +.01865] |

The means weight groups equally. The primary pooled means
were +.01197 and +.00610. Neither direction nor the joint
equivalence rule passed. The registered result is
`UNRESOLVED`. Results over EXACT are descriptive under this
protocol. This comparison is limited to single substitutions
at a grouped edge and does not assign linguistic roles.
No reading or intermediate breakthrough follows.

Three owned checks and both metadata preflights passed.
Producer 7.95 s, independent audit 10.12 s. Four derived
TRAIN frame and twelve archive passes closed. See
[the protocol](../experiments/E1298_EARLIER_PAGE_EDGE_VARIANTS_PROTOCOL.md)
and the closure.
