# E1205 — The position advantage survives hiding spaces and counts

## Plain language

The earlier test hid spaces but supplied how many later words each line had.
We removed that count too. Both models used one common count distribution
learned from other training leaves. They gave probabilities to the same
unspaced glyph streams by adding every legal combination of spaces and counts.

The position-aware model still beat the pooled pair model in both transcriptions,
by about .019 bits per observed glyph. That is 86% of the previous known-count
gain in ZL and 91% in IT. The first word and grouped glyphs were still supplied.
The test does not show that the model can generate adequate Voynich text. The
next check asks whether it predicts the observed number of adjacent word repeats.

## Results and verification

Freeze `f2227d009a`. All 2,137 eligible lines, 86 witness-specific groups and
75,960 tail glyphs were retained. The count law was shifted Poisson with a
shared shape-two Gamma rate per leaf. Its mean excess was estimated exactly
on each fitting partition and shared by every rival. The observed counts were
used only after the marginal scores for the fixed-count check and posterior
diagnostic. Each line's count coefficients include every compatible count.

| Contrast | ZL bits/glyph | Paired range | IT bits/glyph | Paired range |
| --- | ---: | ---: | ---: | ---: |
| AGE_SEP − POOLED_FULL, hidden counts | .018608 | [.009974, .026575] | .019353 | [.014494, .024314] |
| AGE_SEP − POOLED_FULL, known counts | .021662 | [.011379, .030369] | .021257 | [.016284, .026063] |
| AGE_SEP − POOLED_FULL, posterior count vector | .003054 | [−.000625, .006315] | .001904 | [.000065, .003706] |
| AGE_SEP − POOLED_SEP, hidden counts | .056066 | [.040913, .067044] | .040337 | [.035435, .044685] |

`POSITION_ADVANTAGE_WITH_COUNTS_HIDDEN`. Both primary gains cleared .005 and
had positive paired ranges. The count posterior score is the log probability
of the recorded count vector, not a count recovery rate. The common prior
term cancels in the known-count model contrast. All signed leaf effects remain.

Eight source-free checks passed. The independent audit reproduced all count
coefficients with a backward recurrence and integrated the count law with a
different convolution. It checked every known-count coefficient against
E1204, the full leaf scores and all paired draws. Producer 24.997 s, auditor
35.775 s. Four exact TRAIN frame and twelve numeric archive passes closed.
The observations retain grouped units and their initial alignment. Both
models were fitted on annotated training data, and the leaves and witnesses
are related and reused. No language or certified intermediate breakthrough
is established. See [the protocol](../experiments/E1205_POSITION_GAIN_HIDDEN_COUNTS_PROTOCOL.md),
results and
exposure closure.
