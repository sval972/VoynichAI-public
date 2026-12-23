# E1233 — Edge frequencies contribute to scores throughout the line

## Plain language

The earlier word-free model scored unspaced Voynich lines better
in reverse. We separated two ways the ends of lines can affect
that score. The model predicts the first pair it encounters
directly. The frequencies of first and last pairs in its training
lines also change how it predicts glyphs throughout a line.

The second effect contributed about .007 bits per glyph to the
reverse gain in each transcription when every physical group had
equal weight. The direct endpoint contribution was less certain.
The interior contribution was much smaller when each glyph was
weighted equally, so the group-weighted result should not be read
as a uniform manuscript-wide effect. The two parts exactly recover
the scores of the earlier model.

Next test whether the reverse advantage survives when both
directions receive the same endpoint pairs and line lengths. That
will remove the need to predict those endpoint glyphs and lets
us compare what remains in the word-based and word-free models.

## Frozen comparison

Freeze `7f596476b0`, `POSITIVE_INTERNAL_COMPONENT`, independent
`AUDIT_PASS`. Mean bits per grouped glyph and paired 95% resampling
ranges, with physical groups weighted equally.

| Component | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Direct endpoint | .010327 [−.001587, .021743] | .002470 [−.003457, .008459] |
| Internal normalization, primary | .006892 [.003343, .010674] | .006923 [.003576, .010743] |
| Total reverse minus forward | .017219 [.004349, .030074] | .009393 [.002283, .016900] |

Both primary means exceed .005, with positive lower limits.
The pooled internal terms are .000299 ZL and .001168 IT. The
algebra cancels every smoothed triple numerator. The internal
term remains because the left and right pair denominators differ
by training first-pair counts minus training last-pair counts.
This is an attribution for the frozen continuous model on adaptive
TRAIN. It does not determine reading direction, a historical word
mechanism or an intermediate breakthrough.

Six checks passed. Both constructions reproduced every E1232 line
score and group aggregate. Producer 3.75 s, auditor 4.56 s.
All 2,137 lines and 86 witness-specific groups remain. Four TRAIN
frame and four numeric archive passes are closed. See the
[protocol](../experiments/E1233_CONTINUOUS_EDGE_PROTOCOL.md),
closure, and
[next decision](../experiments/20261104_CYCLE33_ENDPOINT_CONDITIONING_DECISION.md).
