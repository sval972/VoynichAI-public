# E1225 — Can the positional spelling model better locate individual spaces?

Cycle 31 block 5 proposal. Freeze code, inputs and criteria before
any new TRAIN pass. See the
[decision](20261104_CYCLE31_SPACE_LOCATION_DECISION.md).
E1204 scored the probability of the recorded whole-space mask
given the same unspaced glyphs and word count. E1205 scored the
unspaced stream with count hidden. Neither tested a proper
prediction of whether each individual gap contains a space.
Compare the existing fixed spelling laws at that endpoint.

Use the E1204 cohort, grouped tail glyph stream, final glyph of
the supplied first word and exact tail word count K. The word
positions of the remaining spaces are hidden during prediction.
Reuse the original off-fold POOLED_FULL and AGE_SEP parameters,
unchanged common stopping law, nonempty words and age cap.
For each internal gap sum the mass of all legal segmentations
with a space there and all legal segmentations without one.
Normalize by the same marginal stream probability. Uniform
placement gives every compatible mask with exactly K−1
internal cuts and the same word-length cap equal probability.
It receives the same stream length and K.

Score the binary log probability of the observed event at
every internal gap, including correctly forced outcomes.
Accumulate cut and no-cut masses directly to avoid cancellation
near probability one. The binary scores are proper for each
gap and are not a joint likelihood over independent gaps.
Verify the expected cut count K−1, reproduce the original
E1204 marginal stream and full recorded-mask probabilities,
and retain all signed effects. Original mask outcomes enter
only after forecasting. No best-mask selection or new stopping fit.

Primary endpoint is AGE_SEP minus POOLED_FULL in bits per
internal gap, equal physical-group weights and 2,000 paired
draws, seeds 1225000/1. Require mean above .005 and positive
lower bound in both transcriptions. Retain each model's
comparison to uniform placement and the proper binary scores
on cuts and noncuts separately. A miss does not establish
equivalence. A gain means better probabilistic location forecasts
under this supplied-count comparison. It establishes neither
the true physical segmentation nor a reading.

Use one pass per view and phase on exact E1165 TRAIN frames and
the respective sealed E1193, E1198 and E1204 numeric outputs.
Verify original 2,137 lines, 86 groups, 75,960 tail glyphs,
physical folds, identities and hashes. Run source history
checks before registration and preserve old closures. No raw
sources, images, external inputs, protected text or new model
fitting. Qualify exhaustive small-mask probabilities, age cap,
forced decisions, exact cut sum and numeric stability. Audit a
separate segment-based dynamic program or equivalent reverse
contractions. Forecast under 90 seconds and 24 MiB output per phase.
Caps are 600 seconds and 128 MiB output per phase. Preserve partials
and retire unused passes on failure. This protocol opens no payload
until code and source identities are frozen.
