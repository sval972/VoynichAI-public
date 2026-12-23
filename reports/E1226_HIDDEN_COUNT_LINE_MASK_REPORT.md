# E1226 — The position-aware model gives more probability to recorded spacing

## Plain language

We asked how much probability the models assign to the exact recorded
spacing of each line when they are given neither its word count nor the
counts of other lines on the same leaf. We used sealed numeric results
to calculate those probabilities. The two models saw the same unspaced
glyphs and used the same prior for word counts.

The position-aware spelling model gave the recorded spacing more
probability in both transcriptions. Part of the gain came from predicting
the count, and part came from the locations of spaces at that count.
Even with the better model, the median probability for the exact
recorded pattern was about 19% in ZL and 13% in IT. The next test will
compare the models' actual top choices with the recorded spacing.

## Frozen outcome

Freeze `80837a57b2`, `MASK_ADVANTAGE`, independent `AUDIT_PASS`.
The 670 ZL and 1,467 IT lines span 42 and 44 physical groups. Equal
group weights, bits per line and paired ranges.

| Gain of AGE_SEP over POOLED_FULL | ZL | IT |
| --- | ---: | ---: |
| Recorded spacing, count hidden | .253929 [.110184, .414898] | .216629 [.118913, .330965] |
| Recorded count for that line | .095062 [.032573, .155813] | .057429 [.006328, .109620] |
| Recorded spacing given that count | .158868 [.024857, .304636] | .159200 [.057917, .269033] |

The posterior of the recorded mask had a median of .191 in ZL and
.129 in IT for AGE_SEP, versus .157 and .116 for POOLED_FULL.
It exceeded one half on 208/670 and 354/1,467 lines for AGE_SEP,
versus 178/670 and 328/1,467 for POOLED_FULL. Those lines have a
unique recorded-mask maximum under their respective model. Lower
posterior mass leaves that question open. The per-line posteriors
share information through the leaf count prior. They do not multiply
to the joint leaf posterior.

Both models use grouped glyphs, a supplied first word, and off-fold
fits on annotated TRAIN. The result concerns the recorded spacing
and does not establish historical segmentation, meaning, or a reading.
Three invented-data checks passed. The independent reverse-order
calculation reproduced every count posterior and reconstructed the
sealed leaf evidence. Producer 28.63 s, auditor 46.44 s. Eight numeric
TRAIN passes closed with no transcription body access. See the
[protocol](../experiments/E1226_HIDDEN_COUNT_LINE_MASK_PROTOCOL.md),
results and closure.
