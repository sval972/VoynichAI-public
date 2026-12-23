# E1272 — Two-glyph carry remains unresolved across an ordinary space

## Plain language

We tested whether the previous word's second-to-last glyph helps
predict the first glyph of the next word. Every model knew the
previous final glyph, the length categories of the two words,
and whether the target was at the end of the line. One model
used just those cues. The other two used the second-to-last
glyph from either the immediately preceding word or the word
two places back. All three shared the same average spelling
prediction before they saw that extra cue.

The immediate cue beat the more distant cue in IT. It did not
reliably beat the one-glyph baseline in either transcription.
The audit confirmed that both transcriptions had ample
examples and reproduced the scores. This leaves open whether
the writing process carries more than one glyph across a space.
It narrows the case for this particular cue at this fixed
strength. The next candidate looks for physical evidence on
places where the transcriptions agree on the glyphs and
disagree about a space.

## Frozen results

Freeze `ebce53a947`. `UNRESOLVED`, independent `AUDIT_PASS`.
Both support gates passed. There were 4,163 ZL and 10,066 IT
targets in 42 and 44 physical groups. Both feature cells had at
least five off-fold examples and differed in their probabilities
at 3,473 and 8,919 targets respectively. Every eligible target
was scored, including cases that fell back to the baseline.

| Contrast, bits per target | ZL mean [95% group range] | IT mean [95% group range] |
| --- | ---: | ---: |
| Immediate cue minus distant cue | +.00505 [−.00719, +.01601] | +.01618 [+.00308, +.02917] |
| Immediate cue minus final-glyph baseline | −.00414 [−.01366, +.00458] | +.00501 [−.00320, +.01401] |
| Distant cue minus final-glyph baseline | −.00919 [−.01980, +.00147] | −.01117 [−.02026, −.00012] |

No law beats both others by the registered margin and sign
rule in both witnesses. The IT advantage for the immediate
cue over the distant cue occurs alongside a loss for the
distant cue relative to the baseline. The one-glyph law has
no reliable advantage over the immediate cue either. The
comparison supplies length and line role, and uses related
and previously explored TRAIN transcriptions. It establishes
neither a causal production mechanism nor a reading. No
intermediate breakthrough is certified.

Five owned checks passed, after correcting the expected length
of an invented three-glyph word. The original owned failure is
preserved. Both real metadata preflights passed before launch.
The audit verified exact feature-marginal equality. Four scoped
TRAIN frame passes closed. Producer 6.84 seconds, auditor 15.01.
See the [protocol](../experiments/E1272_PENULTIMATE_CARRY_PROTOCOL.md)
and closure.
