# E1210 — A recurring line word helps prediction slightly

## Plain language

Earlier tests found that a spelling model predicted too few repeated words.
Giving a reference the actual line vocabulary explained most of that gap.
Here, the models get only the first word. One model draws a potential
recurring word and keeps it for the whole line. Another redraws that word at
every position. The third uses only the original spelling model. The first
two have identical initial predictions and differ in whether they can learn
the identity of a recurring word as they read the line.

Sharing the word improved prediction over both comparisons in both
transcriptions. The gains in IT fell short of the preset threshold. This
leaves a narrower question open. Does this fixed model put enough probability
on repeats even if its gains on complete lines are small? A repeat-specific
check can answer that without adjusting the model or selecting favorable lines.

## Frozen results

Freeze `ff71c899ba`, outcome `MISSED`, independent `AUDIT_PASS`.
The unit is bits per tail glyph. Each physical group has equal weight and
the ranges are the frozen paired resampling intervals.

| Witness | Comparison | Mean | Paired range | Pooled |
| --- | --- | ---: | --- | ---: |
| ZL | SHARED over BASE | .009066 | [.002367, .018167] | .003142 |
| ZL | SHARED over REDRAW | .006666 | [.000016, .015746] | .002633 |
| ZL | REDRAW over BASE | .002400 | [.000766, .004090] | .000509 |
| IT | SHARED over BASE | .004881 | [.002265, .007618] | .002707 |
| IT | SHARED over REDRAW | .003333 | [.000818, .005943] | .002775 |
| IT | REDRAW over BASE | .001548 | [.000246, .002800] | −.000068 |

Both required IT gains miss .005. The lower ZL bound for SHARED over REDRAW
is only .00001643. The pooled gains are below .005 in both witnesses. All
2,137 lines, 86 witness-specific groups, and 75,960 tail glyphs were retained.
The models charge the common count prior and score full words including their
stops at observed boundaries. The mixing weight was a frozen heuristic based
on the earlier TRAIN recurrence deficit. Related transcriptions and adaptive
TRAIN reuse limit the inference. No language, reading, historical mechanism
or intermediate breakthrough is established.

Five source-free checks passed. The auditor recomputed the shared marginal
through sequential posterior prediction, agreeing with the producer's
whole-line sum. Both phases rechecked the archived baseline, count prior
and full cohort. Producer 7.357 s, auditor 7.507 s. Four derived TRAIN frame
and twelve numeric passes closed. See the
[protocol](../experiments/E1210_LATENT_LINE_WORD_PROTOCOL.md),
results and
closure.
