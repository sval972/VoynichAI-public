# E1236 — Original fitting cuts improve the probability of recorded spacing

## Plain language

We gave the models unspaced lines and asked how much probability
they assign to the exact recorded spaces. One model used the
original breaks in fitting. The control used changed interior
breaks with the same glyphs, word lengths and edge words. Neither
model received the evaluated lines' breaks, counts or first words.

The original cuts improved the spacing score in both directions
and transcriptions. Almost all of the difference came from better
break placement at the same word count. This shows that the original
spacing contains information beyond the distribution of word lengths
for these models. The comparison measures probability relative to
one shuffled control. It leaves open how often the top prediction
is exactly right and whether the breaks correspond to physical words.

Next compare the preferences learned from the two transcriptions
using the same lines and glyph strings. That test will ask whether
the models favor their own transcription's recorded breaks.

## Frozen comparison

Freeze `0326d14de7`. `ORIGINAL_MASK_GAIN`, independent
`AUDIT_PASS`. Equal-group original-minus-permuted gains in bits
per line, with paired 95% resampling ranges.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Complete recorded mask, forward | 7.828 [6.653, 8.959] | 8.827 [7.694, 10.086] |
| Complete recorded mask, reverse | 7.780 [6.752, 8.798] | 8.620 [7.530, 9.738] |
| Placement given counts, forward | 7.875 [6.742, 8.985] | 8.714 [7.579, 9.933] |
| Placement given counts, reverse | 7.572 [6.573, 8.585] | 8.351 [7.299, 9.420] |
| Observed count posterior, forward | −.048 [−.237, .136] | .113 [−.032, .260] |
| Observed count posterior, reverse | .208 [.073, .334] | .269 [.152, .384] |

All four primary ranges clear the registered criterion. Scores
are whole-leaf joint log posterior differences divided by the
number of lines. They do not say how many individual lines were
correctly segmented. The model was fitted off physical groups,
within an adaptively reused TRAIN cohort. The two transcriptions
are related. The result does not identify a language or physical
word boundaries and does not meet the certified breakthrough standard.

Nine checks passed. Both calculations matched the unrestricted
E1234 and E1235 scores. Producer 55.67 s, auditor 89.30 s. All
2,137 lines and 86 witness-specific groups remain. Four exact
TRAIN frame and sixteen numeric archive passes are closed.
See the [protocol](../experiments/E1236_CUT_MASK_RECOVERY_PROTOCOL.md),
closure, and
[next decision](../experiments/20261104_CYCLE33_PAIRED_CUT_DECISION.md).
