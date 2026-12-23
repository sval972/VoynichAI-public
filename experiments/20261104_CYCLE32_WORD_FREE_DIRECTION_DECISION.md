# Cycle 32 — Does a word-free predictor show the same reverse gain?

E1230 measured an advantage for scanning unspaced lines in reverse
under both local word models, while their extra age gains were
unresolved by direction. E1231 tested whether line-length likelihood
was responsible. The pooled reverse advantage remained after
conditioning on the entire leaf's observed length vector. That still
leaves two possibilities. The gain may depend on the explicit word
model and its edge treatment, or a simple glyph-context predictor
could exhibit the same asymmetry without inferring any word breaks.

| Candidate | Competing predictions | Decision |
| --- | --- | --- |
| Compare matched word and word-free directional gains | If glyph-to-glyph prediction is enough to reproduce the reverse gain, a continuous predictor should show a similar paired contrast. If the asymmetry depends on word-model structure or edge treatment, the directional gains should differ materially. | Select. Changes whether the observed asymmetry is useful for discriminating word-based descriptions from a credible baseline. |
| Remove the original first and last words | If the gain is mostly at line edges, a matched interior-only comparison could shrink it. | Defer. Supplying original cuts would change the observation, and the continuous comparison can answer a prior question without doing so. |
| Fit a direction-specific learned opening | An opening effect could help or hurt the reverse model. | Park. This would change model capacity before locating whether the existing asymmetry survives a simple control. |

Use the E1231 cohort and archived conditional POOLED_FULL scores.
Fit a continuous order-two glyph model in each direction to exactly
the same grouped TRAIN lines and physical folds, with half-count
smoothing over the same 23 glyphs and a common two-step start
convention. The continuous model fits and predicts without observed
word cuts. Given length, it assigns one normalized probability to
each glyph sequence. Compare reverse-minus-forward gains within
each model, then take their paired difference per group. Keep
both models' absolute predictive scores as diagnostics.

E1124 compared an older stopped-word model with an order-two
process that explicitly emitted spaces and ends. The present control
works on the same fully unspaced strings as E1231 and charges
neither model for the supplied lengths. The tested contrast
distinguishes complete fitted procedures. A model-specific gain
does not isolate which word or edge assumption produced it. No
physical reading direction, translation or language follows.
Only exact derived TRAIN frames and sealed E1231 results are
needed. Freeze the test, pass identities and bounds before reading
those bodies. This decision opens no input.
