# E1204 — The position advantage survives hidden spaces

## Plain language

The position-aware model had an advantage when it knew where the spaces were.
We removed the spaces in the tail of each line and asked the model to predict
the same glyph stream. Both rivals still received the first word and the
number of later words. The calculation added the probabilities of every legal
way to place the missing spaces.

The position-aware model still beat the pooled pair model in both transcriptions,
by about .022 bits per observed glyph. It also assigned more probability to
the recorded spaces given the stream. The test leaves the original grouped
glyphs intact, so it does not recover the text's units or read the words. The
next question is whether the advantage survives when word count is also hidden.

## Results and verification

Freeze `ce9543e8fe`. All 2,137 admitted lines, 86 witness-specific groups and
75,960 observed tail glyphs were retained. The three models use the same stop
probabilities and the same nonempty-word and age rules. The joint score for
the recorded boundaries equals the score for the unspaced stream plus the
log probability of the recorded boundaries given that stream.

| Contrast | ZL bits/glyph | Paired range | IT bits/glyph | Paired range |
| --- | ---: | ---: | ---: | ---: |
| AGE_SEP − POOLED_FULL, hidden spaces | .021662 | [.011173, .030532] | .021257 | [.016372, .026063] |
| AGE_SEP − POOLED_FULL, visible spaces | .027773 | [.018293, .036385] | .027104 | [.020830, .033739] |
| AGE_SEP − POOLED_FULL, posterior boundary probability | .006112 | [.000222, .013878] | .005847 | [.002014, .010028] |
| AGE_SEP − POOLED_SEP, hidden spaces | .056847 | [.038696, .068542] | .041482 | [.036877, .045918] |

`POSITION_ADVANTAGE_WITH_SPACES_HIDDEN`. Both primary gains exceeded .005,
with positive paired ranges. On the equal-leaf scale about 78% of the original
gain survives. The posterior boundary score is a probability for the recorded
mask, not a measure of exact boundary recovery. The first word and number of
later words remain supplied. Original annotation also informed grouped-unit
formation and model fitting.

Eight source-free checks passed. The audit reconstructed the E1198 factors
and all true-boundary scores, used a backward rather than forward recurrence,
and verified every line and resample. Producer 10.271 s, auditor 11.475 s.
Four exact TRAIN frame and eight numeric archive passes closed. No protected
or raw input was accessed. Related witnesses and adaptively reused TRAIN
folios limit independence. No language or certified intermediate breakthrough
is established. See [the protocol](../experiments/E1204_POSITION_GAIN_HIDDEN_SPACES_PROTOCOL.md),
results and
exposure closure.
