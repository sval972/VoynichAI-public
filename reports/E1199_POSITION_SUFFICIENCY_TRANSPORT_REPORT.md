# E1199 — The position advantage transports, with one unresolved comparison

## Plain language

The training study found that knowing a glyph's position can make two separate
glyph effects more predictive than a table for the pair. We froze all four
rivals and compared their predictions on the 17 previously evaluated validation
groups. The comparison uses positions three through seven within known tail
words, so the missing first word of each line does not affect it.

The position-aware separate-effects model beat both pooled models in both
transcriptions. It also beat the position-aware pair model in IT. In ZL that
last comparison remained uncertain, with a range wide enough to allow a
meaningful pair-model advantage. The complete transport criterion therefore
remains unresolved. This establishes a useful positional predictor under the
tested setup, while the narrower question of whether separate effects suffice
at fixed positions remains open across witnesses.

## Results and verification

Protocol freeze `1313168423`, model and scope freeze `dad0e541ca`. The exact
age counts were reconstructed from the five archived TRAIN fits. The two
model bundles agreed before VAL access. A preaccess registration draft refused
extra readiness paths. The exact numeric paths were selected before any source
body read. Model and scientific specifications did not change.

Both witnesses retained all 17 groups. ZL had 307 eligible lines and 5,667
target-position glyphs. IT had 668 and 12,742. The 34 IT known tails excluded
by segmentation match E1194. Eligibility of the unavailable first word remains
unknown. Gains use all 9,784 ZL and 22,595 IT known-tail units as denominators.

| Contrast | ZL bits/glyph | Paired range | IT bits/glyph | Paired range |
| --- | ---: | ---: | ---: | ---: |
| AGE_FULL − AGE_SEP | .001925 | [−.006145, .011653] | −.014348 | [−.026085, −.002788] |
| AGE_SEP − POOLED_SEP | .075496 | [.067919, .084156] | .039772 | [.031578, .047332] |
| POOLED_FULL − AGE_SEP | −.035315 | [−.045776, −.025637] | −.023372 | [−.030221, −.017386] |
| POOLED_FULL − POOLED_SEP | .040181 | [.030471, .051139] | .016400 | [.005193, .027103] |

`UNRESOLVED`. The ZL upper bound .011653 exceeds the .005 sufficiency margin.
No alternative weighting was used. In particular the ZL pooled AGE_FULL minus
AGE_SEP score is negative, while the equal-leaf primary estimate is positive.
The records preserve both. AGE_SEP beat POOLED_FULL on every leaf in both views.

Seven source-free checks passed. The audit separately verified the model
tables, identities, positions, contrasts and all paired draws. Six TRAIN
archive passes and four reused-VAL passes are closed. No reconstructed VAL
words were saved and no fresh protected scope was opened. Related witnesses,
reused groups and a single position/shrinkage choice limit the conclusion.
No language, historical counter or intermediate breakthrough is established.
The next candidate is a paired historical control for whether documented
abbreviation changes the same position and glyph interaction signature.
See [the protocol](../experiments/E1199_POSITION_SUFFICIENCY_TRANSPORT_PROTOCOL.md),
results and
exposure closure.
