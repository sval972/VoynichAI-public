# E1243 — The tested later interior model worsens first-glyph prediction

## Plain language

We asked whether the later glyphs in a word help predict its
first glyph. Every model knew the preceding word's last glyph,
the second and third glyphs, the length, the last glyph and
whether the word ended the line. The two larger models also
used the fourth glyph or the whole remaining interior.

The model with the whole interior did worse than the fourth-glyph
model on held-out physical groups in both transcriptions. Adding
the fourth glyph also worsened the score relative to the local
model. There was enough repeated fitting context for the test.
This rules against the tested predictions under this particular
fit. Sparse keys and the smoothing rule still affect the
comparison. It does not rule out longer dependencies in general.

Next test a specific directional prediction from a previously
supported neighboring-word effect. Compare a leading q when
only the preceding word ends in y against the same word base
when only the following word ends in y.

## Frozen results

Freeze `1a41265281`. `DISTAL_ONSET_LOSS`, independent `AUDIT_PASS`.
Equal-group differences in bits per target and paired 95% ranges.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Full interior minus fourth glyph, primary | −.0406 [−.0710,−.0142] | −.0395 [−.0629,−.0190] |
| Fourth glyph minus local | −.0348 [−.0651,−.0067] | −.0422 [−.0704,−.0156] |

Scored all 1,431 ZL and 3,122 IT targets. The full key was
present in the off-fold fit for 701 ZL and 1,712 IT targets,
in 36 and 39 physical groups. Both support gates passed.
Adaptive TRAIN and related witnesses limit inference. No
reading, language inference or certified intermediate
breakthrough follows.

Six checks passed. Producer 2.85 s, auditor 2.67 s. Four exact
TRAIN frame passes closed. See the
[protocol](../experiments/E1243_DISTAL_ONSET_PROTOCOL.md),
closure, and
[next decision](../experiments/20261104_CYCLE34_Q_FLANK_DECISION.md).
