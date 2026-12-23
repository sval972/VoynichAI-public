# E1231 — The reverse gain survives when line length is given

## Plain language

The previous comparison found that a local word model gave higher
probability to lines in reverse. That score included how well it
predicted each line's length. Here we gave both directions the length
of every line and compared only the probabilities of the glyph
sequences. We still hid all word breaks and word counts.

The reverse gain was almost unchanged in both transcriptions. Better
line-length prediction accounts for very little of the score difference
in these fitted models. Reversal still changes how the model treats the
line edges and how it combines local context with possible breaks.
This is evidence about the models and does not determine how the
manuscript was read. The next test will see whether a predictor with
no word model shows the same reverse gain.

## Frozen comparison

Freeze `fbfdf19ea5`. `REVERSE_GLYPH_GAIN`, independent
`AUDIT_PASS`. Equal-group mean reverse-minus-forward in bits per
grouped glyph, with 2,000 paired draws per witness.

| Component | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Joint unspaced glyph and length likelihood | .032221 [.017788, .047233] | .030905 [.022394, .039933] |
| Length-only likelihood | .000130 [−.001200, .001074] | .000217 [−.000314, .000646] |
| Glyph likelihood given lengths, primary | .032091 [.017668, .047548] | .030688 [.022146, .039808] |

Both primary means exceed .005 and both lower endpoints are positive.
The decomposition uses the observed line-length vector for the whole
leaf and preserves the shared Gamma count mixture. The original
likelihood totals are verified from E1230. Both positive word-length
kernels normalize under the age cap. The two constructions agree on
the group likelihoods and resampling. All 2,137 lines and 86
witness-specific groups remain. This is adaptive TRAIN in two related
transcriptions, under the same local word and edge procedures. It
provides neither a reading nor a certified intermediate breakthrough.

Fourteen checks passed, including complete small-alphabet line and
word enumeration. Producer 15.68 s, auditor 21.60 s. Four exact
derived TRAIN frame and twelve numeric archive passes closed.
See the [protocol](../experiments/E1231_DIRECTIONAL_LENGTH_PROTOCOL.md),
closure, and
[next decision](../experiments/20261104_CYCLE32_WORD_FREE_DIRECTION_DECISION.md).
