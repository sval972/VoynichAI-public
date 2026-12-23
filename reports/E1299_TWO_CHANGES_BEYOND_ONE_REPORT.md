# E1299 — Extra gain from two-glyph variants remains uncertain

## Plain language

Words from earlier lines on a page can improve prediction
of the manuscript's spellings. We separated variants with
one changed glyph from variants with two. The main test
asked whether the two-change words help after the model
already accounts for exact repeats and single changes.
Every rule saw the same donor words and target information.

Adding two changes gave a small positive estimate in both
transcriptions. Both uncertainty ranges cross zero, so the
additional gain remains unresolved. Single changes helped
in both transcriptions when added to the two-change rule.
That comparison was descriptive under the frozen protocol.
A separate question is whether a two-change pair has an
attested spelling between its endpoints more often than
the spelling baseline predicts.

## Frozen results

Freeze `0e142a7ca9`. The support gate passed with 984 ZL
targets in 31 groups and 5,819 IT targets in 41 groups.
Of those, 262/2,214 had exact matches, 464/3,531 had
single changes and 587/4,416 had two changes. A target
can match several donor categories. E1291's combined
gain was reproduced to the frozen tolerance.

| Contrast, bits per target | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| BOTH minus ONE, primary | +.02224 [−.00294, +.04832] | +.00977 [−.00937, +.02820] |
| BOTH minus TWO | +.04956 [+.01754, +.09053] | +.03103 [+.01539, +.05162] |
| BOTH minus EXACT | +.07678 [+.03558, +.11938] | +.04341 [+.01826, +.06694] |
| ONE minus TWO | +.02733 [−.01708, +.08104] | +.02127 [−.00536, +.05371] |
| ONE minus EXACT | +.05454 [+.02126, +.09560] | +.03364 [+.01632, +.05528] |
| TWO minus EXACT | +.02722 [+.000003, +.05578] | +.01238 [−.00764, +.03143] |

Means weight physical groups equally. The primary pooled
estimates were +.01544 and +.01396. Neither direction nor
equivalence passed. The registered result is `UNRESOLVED`.
The test concerns predictive variants at a supplied length.
It does not identify a historical edit sequence or establish
an intermediate breakthrough.

Six owned checks and both metadata preflights passed.
Producer 20.15 s, independent audit 21.60 s. Four derived
TRAIN frame and twelve archive passes closed. See
[the protocol](../experiments/E1299_TWO_CHANGES_BEYOND_ONE_PROTOCOL.md)
and the closure.
