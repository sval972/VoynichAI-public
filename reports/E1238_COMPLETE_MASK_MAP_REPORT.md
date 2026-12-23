# E1238 — Exact spacing improves over the shuffled control and remains below half

## Plain language

We gave each model a complete unspaced line and asked it for
the single most probable set of breaks. The first word and the
word count were both hidden. Models fitted on recorded breaks
recovered more lines than models fitted on shuffled breaks.
The original reverse fit recovered more lines than the original
forward fit, but the best result was still only 242 of 670 lines
in ZL and 458 of 1,467 lines in IT.

The results show that the original cuts help exact recovery.
They also show how much error remains when the decoder must
commit to one complete mask. Next check whether the two directions'
agreement selects more reliable lines than using either direction's
confidence alone. All these scores concern recorded spacing in
the training transcriptions. They leave the physical breaks,
reading direction and meanings open.

## Frozen comparison

Freeze `cff4268007`. `RELATIVE_GAIN_ONLY`, independent
`AUDIT_PASS`. Equal-group exact-mask rates and paired
95% resampling ranges, with all original lines retained.

| Fit | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Original forward | .288 [.231, .346] | .228 [.190, .266] |
| Original reverse | .381 [.324, .434] | .310 [.266, .355] |
| Shuffled forward | .075 [.048, .103] | .065 [.043, .090] |
| Shuffled reverse | .085 [.057, .115] | .084 [.062, .107] |
| Forward gain over shuffled | .213 [.159, .265] | .162 [.131, .192] |
| Reverse gain over shuffled | .297 [.247, .345] | .226 [.185, .265] |

All four relative gains clear the margin. The absolute criterion
requires each original fit's lower bound above .50. All miss.
Ties count as misses. The model uses marginal posterior maxima
for each line, with other line counts integrated jointly at the
leaf. The count diagnostic is the count of the top complete mask.
The first-cut diagnostic is always in original coordinates.

| Original fit | Exact masks ZL/IT | Exact counts ZL/IT | Exact first cut ZL/IT | Ties ZL/IT |
| --- | ---: | ---: | ---: | ---: |
| Forward | 171/343 | 267/562 | 413/902 | 0/2 |
| Reverse | 242/458 | 311/668 | 558/1,191 | 1/1 |

All 2,137 lines and 86 witness-specific groups remain.
This is adaptive TRAIN in related transcriptions with the grouped
alphabet and at-least-three-word cohort. The scores do not
constitute a reading or a certified intermediate breakthrough.

Eight checks passed. Both lattice orders reproduced the archived
likelihoods and mask scores and matched all final predictions
and tie dispositions. Producer 104.82 s, auditor 179.83 s.
Four exact TRAIN frame and twelve numeric archive passes closed.
See the [protocol](../experiments/E1238_COMPLETE_MASK_MAP_PROTOCOL.md),
closure, and
[cycle review](RESEARCH_CYCLE33_SYNTHESIS_20261104.md).
