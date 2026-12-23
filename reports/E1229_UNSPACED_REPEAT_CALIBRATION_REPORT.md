# E1229 — Seeing the glyph stream removes the repeat shortfall

## Plain language

An earlier experiment found that a local spelling model generated
too few exact repeats of neighboring words. This time the model saw
the real line with every space removed. It considered all possible
word breaks and counted how often neighboring words would be
identical under those breaks. The first word was hidden and pairs
involving it were outside the target, matching the earlier repeat
definition.

Instead of predicting too few repeats, the position-aware model now
estimated about 57 repeats where ZL records 49, and about 117 where
IT records 110. The test did not establish that the estimates were
close enough in both transcriptions. The excess was consistent across
the paired resamples in ZL and uncertain in IT. The model can still
generate too few repeats when it has to invent the glyphs itself.
These results leave open whether it assigns repeats to the right
locations and what made the manuscript repeat words in the first place.

A general rule favoring repeated words would move the estimates in
the wrong direction in this test. Next compare the same spelling
models when they scan the unspaced lines in opposite directions. That
can test whether the benefit of tracking word age is specific to one
direction while holding the actual glyph sequences fixed up to reversal.

## Frozen comparison

Freeze `b061fd04ab`. `UNRESOLVED`, independent `AUDIT_PASS`.
Equal-group residuals are observed minus
posterior expected repeats per line, with 2,000 paired group draws.

| Witness | Lines | Groups | Observed | AGE_SEP expected | POOLED_FULL expected | AGE_SEP residual | Paired 95% range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ZL EVA | 670 | 42 | 49 | 57.1895 | 58.3557 | −.013371 | [−.026602, −.002704] |
| IT EVA | 1,467 | 44 | 110 | 116.6177 | 118.8924 | −.005295 | [−.014394, .003317] |

Neither a positive persistent deficit nor equivalence within ±.01
passed. AGE_SEP improves absolute group residuals over POOLED_FULL by
.002293 and .000887 repeats per line, with both paired ranges crossing
zero. These differences are descriptive. Full-stream likelihood is
separate from conditional recurrence calibration. In E1206, even
supplying counts and the first word left the free-generation expected
counts well below the same observed targets.

Both studies use related transcriptions, a restricted grouped alphabet
and adaptive TRAIN. E1229 retains the original at-least-three-word
cohort. It predicts the mean count rather than checking individual
locations or reproducing the historical process. No decipherment or
intermediate breakthrough is established.

Eleven checks passed. The producer propagated a repeat-count moment
along with total mass. The auditor fixed each eligible pair and
independently summed all compatible flanking paths. Both recovered
the E1228 group evidence and first-cut diagnostics. Producer 49.60 s,
auditor 74.65 s. Four exact derived TRAIN frame and sixteen numeric
archive passes are closed. See the
[protocol](../experiments/E1229_UNSPACED_REPEAT_CALIBRATION_PROTOCOL.md),
closure and
[next decision](../experiments/20261104_CYCLE32_DIRECTIONAL_AGE_DECISION.md).
