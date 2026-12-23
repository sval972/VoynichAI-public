# E1235 — Original cuts improve prediction in both directions

## Plain language

We asked whether the reverse prediction gain comes from the
placement of interior word breaks. We changed most of those
breaks in the fitting data while keeping each line's glyphs,
word lengths, and first and last words. We evaluated the original
and changed models on the same unspaced lines. Both received the
length and first and last two glyphs of every line.

The models fitted with the original cuts predicted the remaining
glyphs better in both directions and both transcriptions. But the
reverse gain persisted when fitting cuts were changed. The
registered comparison of directional gains was unresolved, with
both ranges crossing zero. The original cuts therefore help
prediction in these models, while their particular contribution
to the difference between directions remains uncertain.

The next study asks whether the same fitting advantage helps
recover the recorded cuts themselves. Better glyph prediction
alone cannot establish that the cuts identify historical words
or determine how the manuscript was read.

## Frozen comparison

Freeze `44f641dda5`. `UNRESOLVED`, independent `AUDIT_PASS`.
Equal-group bits per grouped glyph, with paired 95% resampling ranges.

| Comparison | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Original minus control reverse gain, primary | −.001505 [−.010655, .007158] | −.002138 [−.006242, .001903] |
| Control reverse gain | .021312 [.012324, .031448] | .025400 [.018333, .031785] |
| Original reverse gain | .019807 [.007035, .033638] | .023262 [.015553, .030398] |
| Original minus control, forward | .021843 [.009479, .033400] | .023113 [.012977, .032508] |
| Original minus control, reverse | .020337 [.009344, .031780] | .020974 [.010061, .029654] |

The support gate passed. Cuts changed on 592 of 670 ZL lines
in 41 groups and 1,339 of 1,467 IT lines in 43 groups. Every
original line remains, including unchanged cases. The final
two contrasts are secondary. This is one deterministic shuffle
on adaptive TRAIN with related transcriptions. It neither
establishes physical segmentation nor meets the certified
intermediate-breakthrough standard.

Eleven checks passed. Producer 74.92 s, audit 129.59 s.
Four exact TRAIN frame and eight numeric archive passes closed.
See the [protocol](../experiments/E1235_INTERIOR_CUT_CONTROL_PROTOCOL.md),
closure, and
[next decision](../experiments/20261104_CYCLE33_CUT_RECOVERY_DECISION.md).
