# E1207 — Immediate duplication misses the complete-word criterion

## Plain language

The position-aware model predicted too few exact adjacent repeats. We added
a small probability of repeating one prior word. One model could repeat the
immediately preceding tail word, and another could repeat the word two back.
Both paid the same cost on every eligible word, including words that did not
repeat. The no-copy model remained the baseline.

Immediate copying improved the score slightly over the baseline in both
transcriptions. The gains fell below the preset margin, and it did not
reliably beat two-back copying. The joint criterion therefore failed. Exact
repeats do not by themselves establish an immediate copying mechanism. The
next question is whether the no-copy model underpredicts repeats at both
distances once the two have identical target positions.

## Results and verification

Freeze `515080787b`. Both copy routes used the same fixed weight 1/128 and
the same 3,577 ZL and 8,832 IT eligible word positions. The first two tail
words used the unchanged model. All 2,137 lines, 16,683 tail words and
75,960 grouped tail glyphs remain in the score. The common count prior was
charged and cancels in the model contrasts.

| Witness | NEAR − BASE | Paired range | NEAR − FAR | Paired range |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | .003057 | [.000082, .006472] | −.002059 | [−.012836, .005623] |
| IT EVA | .001992 | [.000424, .003822] | .000517 | [−.001539, .002682] |

Bits per all tail glyphs, equal leaves. Observed exact matches on the shared
targets were 42 NEAR versus 44 FAR in ZL, and 93 versus 108 in IT. The scores
depend on the probability the baseline already gives each matched spelling,
as well as on match frequency. Both positive pooled NEAR gains over BASE are
preserved, and the pooled NEAR versus FAR signs also disagree. `MISSED` under
the frozen criterion. No additional copy weights, donor lags or variants.

Seven source-free checks passed. The independent audit cut words at stop
positions, verified the original baseline factors and both routes, and
reproduced all group scores and paired draws. Producer 6.249 s, auditor
7.016 s. Four exact TRAIN frame and twelve numeric passes closed. No raw,
historical or protected input was accessed. This is a bounded prediction
comparison, with supplied first words and visible boundaries. It identifies
no historical copying process, language or intermediate breakthrough. See
[the protocol](../experiments/E1207_IMMEDIATE_DUPLICATE_PROTOCOL.md),
results and
exposure closure.
