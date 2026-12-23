# Wrapped gallows have a distinct local context in the tested model

4 November 2026. Cycle 72 block 4. E1434 frozen at `6b4e987906`.
WRAPPED_ADVANTAGE, AUDIT_PASS.

## Plain-language account

A wrapped gallows is a gallows letter transcribed between the letters
`c` and `h`. We tested whether nearby characters are predictable
from the contexts of a standalone gallows and a standalone `ch`
bench. We compared that forecast with one that learns directly from
wrapped examples on other training folios. Each model received the
same number of examples for the same gallows identity, position
category in the line, and side of the neighbor.

The forecast learned directly from wrapped examples won in both
transcriptions, by about two bits per neighboring character. The
combined bench and standalone forecast also scored below either
component alone and below the general neighbor forecast. This rules
against the specified way of combining component contexts for these
training examples. Wrapped gallows may still occupy different places
inside words. A next study can ask whether the advantage remains
after controlling for those places and for word length.

## Observations

Contrasts are physical-group-weighted bits per side opportunity with
paired 95% resampling intervals. Positive favors the first forecast.

| Contrast | ZL | IT |
|---|---:|---:|
| Composition minus background | −1.320 [−1.737, −.915] | −1.335 [−1.679, −.967] |
| Composition minus bench | −.536 [−.799, −.273] | −.699 [−.896, −.507] |
| Composition minus standalone gallows | −.921 [−1.161, −.661] | −.899 [−1.096, −.689] |
| Composition minus wrapped | −2.089 [−2.599, −1.565] | −2.211 [−2.649, −1.742] |
| Wrapped minus background | .769 [.598, .931] | .875 [.716, 1.031] |

Wrapped minus composition is also positive descriptively on each
side. Left and right are 2.996 and 1.687 bits in ZL and 2.944 and
1.692 in IT. These side summaries have no separate decision gate.
Both sides passed the donor support gate in both witnesses.

| Witness | Left targets | Left supported (groups) | Right targets | Right supported (groups) | Parser-excluded lines |
|---|---:|---:|---:|---:|---:|
| ZL | 218 | 184 (32) | 294 | 274 (39) | 9 |
| IT | 488 | 467 (40) | 681 | 663 (43) | 105 |

All 1,681 side opportunities enter the scores. The audit reproduced
all target identities, scores, donor sizes, support, and summaries
with the alternate parser, heap-based selection and exact rational
probabilities. Four derived TRAIN passes closed. No protected data
were accessed.

## Inference and next decision

Standalone component contexts do not transfer via the frozen
multiplicative rule. A separate wrapped distribution is a stronger
forecast for this sample even with exposure matched. This is a
manuscript-relevant discrimination between specified probability
models. The transcription pair shares the same manuscript and the
test does not control within-word position or length. The result
falls short of the intermediate breakthrough standard. It establishes
neither a physical glyph analysis nor a decipherment.

Close the exact model grid. Next compare the explanation that the
wrapped advantage is accounted for by word length and within-word
placement with the explanation that it survives those controls.
Match supports prospectively and park the attribution if common
support is inadequate.
