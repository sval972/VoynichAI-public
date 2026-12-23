# E1234 — The reverse gain persists with both endpoint pairs supplied

## Plain language

The earlier word model scored unspaced lines better in reverse.
Here we gave both directions the length and the first and last
two glyphs of every line. They had to predict only the glyphs in
between, with all word breaks and counts still hidden.

The word model still scored better in reverse in both
transcriptions. Giving it the endpoint pairs reduced the gain
from roughly .032 to .020 bits per glyph in ZL and from .031
to .023 in IT. The word-free model also kept a smaller gain of
about .006 in both. Supplying the ends accounts for part of the
word model's difference. The rest concerns the fitted model's
probabilities for the remaining glyphs and gives no historical
reading direction.

The next test will change the recorded interior cuts used for
fitting while keeping the glyph strings, first and last word
lengths, and all word lengths and counts. That can show whether
the retained gain depends on the placement of those cuts.

## Frozen comparison

Freeze `687dfd425a`. `REVERSE_INTERIOR_GAIN`, independent
`AUDIT_PASS`. Equal-group mean reverse-minus-forward
bits per original grouped glyph, 2,000 paired draws.

| Component | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Word model given length and endpoint pairs, primary | .019807 [.006437, .032487] | .023262 [.015776, .030515] |
| Word-free model given length and endpoint pairs | .006296 [.003019, .009699] | .006504 [.003060, .009960] |
| Excess word-model gain, diagnostic | .013511 [.000506, .026076] | .016758 [.011147, .022649] |
| Word-model endpoint contribution at fixed lengths | .012284 [.006778, .018115] | .007426 [.004221, .010694] |
| Word-free endpoint contribution at fixed lengths | .010923 [−.001354, .022050] | .002889 [−.003225, .008657] |

The primary means exceed .005 and both lower bounds are positive.
The directional fits still differ in treatment of word cuts and
line edges. The excess contrast is secondary and does not isolate
which difference matters. All 2,137 lines and 86 witness-specific
groups remain. Short lines whose endpoint pairs overlap retain
their effects in the shared count integral. The two witnesses are
related and use adaptive TRAIN. No reading, historical mechanism
or certified intermediate breakthrough follows.

Nine checks passed. Both endpoint propagation orders and the
independent fits reproduced the entire comparison. Producer
61.24 s, auditor 94.28 s. Four exact TRAIN frame passes and
sixteen numeric archive passes are closed. See the
[protocol](../experiments/E1234_ENDPOINT_CONDITIONING_PROTOCOL.md),
closure, and
[next decision](../experiments/20261104_CYCLE33_INTERIOR_CUT_DECISION.md).
