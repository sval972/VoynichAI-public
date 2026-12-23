# Exact cross-letter comparison lacks left-neighbor support in ZL

4 November 2026. Cycle 73 block 2. E1437 frozen at `876ad57235`.
UNASSESSABLE_SUPPORT, AUDIT_PASS.

## Plain-language account

We asked whether wrapping one gallows letter changes its neighboring
characters in the same way as wrapping another letter. A model
learned the change from the other letter and applied it to the
standalone form of the target letter. It competed with a forecast
learned directly from wrapped examples of the target letter and a
forecast that made no wrapping adjustment. All used equal-sized
training samples from other folios, matched for word length and
position and excluding the same word frame.

Only the letters transcribed as `k` and `t` had enough eligible
examples for scoring. The ZL transcription did not have enough
left-neighbor cases for the two-transcription test. IT cleared the
support threshold, but its estimate of the benefit of transfer
remains uncertain. The result leaves shared versus letter-specific
context open. A next candidate can test whether wrapping gives a
cue across a word boundary, beyond the visible signs at the junction.

## Observations

Each side required at least 50 scored opportunities in 12
physical groups. At least two focal identities also needed 25
opportunities in eight groups.

| Witness | Left scored / eligible (groups) | Right scored / eligible (groups) | Focal k using t | Focal t using k |
|---|---:|---:|---:|---:|
| ZL | 34 / 218 (19) | 131 / 294 (28) | 98 (19 groups) | 67 (20 groups) |
| IT | 177 / 488 (30) | 398 / 681 (39) | 345 (31 groups) | 230 (35 groups) |

There were zero scored focal `f` and `p` cases. The registered
single-witness summaries below describe IT and cannot satisfy
either cross-witness decision rule. Units are equal-group bits
per side with paired 95% resampling intervals.

| IT contrast | Mean and interval |
|---|---:|
| Transfer minus plain | .100 [−.013, .213] |
| Own minus transfer | .040 [−.056, .128] |
| Own minus plain | .139 [.011, .264] |

The alternate parser, donor selection and exact-ratio audit
reproduced the 1,681 E1436 identities and filtered plain and
wrapped donor counts. It also agreed on all 740 supported
target scores and the support failure. Six exact TRAIN-derived
passes closed. No threshold or side was changed after scoring.

## Inference and next decision

Sparse left-side support prevents a joint decision under these
exact controls. IT gives single-witness evidence that the own
wrapped forecast improves over plain. It leaves both the transfer
gain and the extra benefit of own training uncertain. This falls
below the intermediate breakthrough standard. Park this exact
cross-letter model. Check a different observable before further
work on gallows: whether within-word wrapping forecasts the next
word beyond known word-junction and placement effects. Compare
that candidate with existing boundary models and require adequate
matched TRAIN support before interpretation.
