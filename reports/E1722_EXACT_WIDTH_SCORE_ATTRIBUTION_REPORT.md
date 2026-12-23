# E1722 — The internal-i spelling advantage survives exact word-width matching

## In plain language

The earlier internal-i model might have won simply because it
gave better odds to short and long words. We calculated each
model's exact probability for every observed word length. Then
we compared how well the two models predicted the actual spelling
among words of that length.

Most of the advantage survives. Across the two transcriptions,
about 87% and 94% of the average forecast gain comes from spelling
at the same length. Both clear the preset margin. This matters
because learning the total length distribution alone cannot account
for this comparison. The result concerns the two fitted laws and
recorded spellings on training pages. It gives no evidence of a
historical sign value or word meaning. The generation failures in
earlier studies remain unresolved.

The next question is whether the within-length advantage survives
when the clock is trained on a different mixture of manuscript
groups, with the rest of the word model held fixed.

## Frozen results

`SPELLING_BEYOND_WIDTH`. Equal-group bits per word for CAL_CLOCK
minus CAL_BASE, with paired fixed-fit 2,000-resample group ranges.

| View | Complete | Exact width | Spelling given exact width |
| --- | ---: | ---: | ---: |
| ZL | +.064334 [.039395, .089598] | +.008522 [.006477, .010682] | +.055811 [.031436, .080818] |
| IT | +.049672 [.025016, .082085] | +.003202 [.002273, .004097] | +.046470 [.022009, .078995] |

The complete means match E1719. Width is evaluated exactly
through 13 signs in each view. The identity holds at each word.
The exact-width conditional pooled gains are +.021743 and
+.006477, smaller than the equal-group means. The wider realized
unfamiliar-word panel is unresolved in both views. For unfamiliar
words with an internal i run, the conditional equal-group gains
are +.579882 [.059336, 1.233849] and +.311338 [.041732, .597051].
The corresponding pooled values are +.054677 and −.053214.
These cohorts are descriptive, with no change to the prediction
event. No new generation test or new manuscript confirmation.
No certified intermediate breakthrough.

## Verification and closure

The producer uses prefix and suffix convolution. The auditor
uses a product-state automaton. Invented exhaustive enumeration
checks both the single-run masses and the final calibrated width
marginal. `AUDIT_PASS` maximum difference 7.772e−15. The two
passes took 7.88 and 8.45 seconds and stayed under 111 MB.
Two exact derived TRAIN passes are closed.
[Protocol](../experiments/E1722_EXACT_WIDTH_SCORE_ATTRIBUTION_PROTOCOL.md)
and closure.
