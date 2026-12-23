# E1937 - The first-word-free TRAIN gate leaves validation unused

## In plain language

The saved validation ledgers retain only the words after
the first word of each line. Before using them, we removed
the first words from the training comparison. The model
that keeps midpoint totals still predicts the exact
repetition rate closely. The free-shuffle model again
predicts too few repeats at the point. One of its ranges
now crosses zero in one transcription. The full
predeclared discrimination gate therefore missed and
the validation files were never opened.

## Frozen evidence

Observed minus expected cross-line exact repeats per
thousand all-width same-page pair opportunities.
Each range uses the same physical-group weighting
as the corresponding point.

| Model and orientation | ZL EVA | IT EVA |
|---|---:|---:|
| Free half stocks, heads fixed | +2.713 [−.702,5.342] | +4.632 [3.584,5.843] |
| Free half stocks, tails fixed | +3.951 [2.515,5.598] | +4.800 [3.778,6.018] |
| Midpoint totals, heads fixed | +.308 [−.097,.766] | +.339 [−.012,.784] |
| Midpoint totals, tails fixed | +.339 [−.082,.810] | +.502 [.173,.909] |

All four midpoint-count intervals, means and deletions
remain inside ±1. Three of four stock-only comparisons
pass their prespecified directional test. The ZL
heads-fixed point exceeds +1 under every deletion.
Its interval crosses zero. Frozen outcome
TRAIN_TAIL_APPLICABILITY_MISSED. The removed-word
condition increases the observed equal-group point
to 8.533/9.156 per thousand. It is a different
opportunity pattern from E1936's whole-line target.
This was a comparability check. There is no validation
estimate and the original TRAIN result remains intact.

Support passes for 682/1,575 strict TRAIN lines in
43/45 original groups. Multi-line relabeling support
is 2,363/2,596 tokens across 37/35 ZL groups and
7,821/8,658 tokens across 43/43 IT groups. The scored
words preserve original positions. No first-word
reconstruction or invented first role was used.

## Audit and scientific disposition

Freeze 6475f5faba14d92b6c9fa96ddac044c0cd74b475.
The two failed invented checks and original versions
remain. One import targeted the wrong module for
the alphabet and one q-only fixture had only one
tail token. The corrected final fixture exercises
all three permitted inputs with source-free words.
Native archives are byte-identical. Runtime 4.72
and 8.69 seconds, below 98 MiB. Two exact E008
derived passes closed; all four E1111 passes retired
unused. No protected payload, raw, image, outside
or other-witness access and no retry. All combined
records keep their predeclared exposure label
VAL_EXPOSED_NEVER_TRAIN_DESIGN.

This constrains how the full TRAIN result travels
to the reduced observation. It supplies no language
or meaning evidence or certified intermediate
breakthrough. Proceed with the TRAIN-only question
committed before the proposed validation intake.
[Protocol](../experiments/E1937_REUSED_MIDPOINT_EXACT_TRANSPORT_PROTOCOL.md) |
Closure.
