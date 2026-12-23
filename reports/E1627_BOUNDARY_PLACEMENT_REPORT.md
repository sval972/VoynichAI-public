_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1627 — Documented boundaries help whole-word prediction, with a smaller dependence gain

## In plain language

We kept each word's spelling, size and list of piece widths.
Then we compared its documented boundaries with seven placements
obtained from comparable words in the same manuscript group.
Every forecast was fitted separately outside the query's physical
fold. All had to predict the same complete typed word.

The documented boundaries gave substantially better whole-word
scores in both readings. Models using only separate letter
probabilities also benefited strongly. On all movable words,
learning which letters go together provided a larger extra gain
with artificial boundaries. On unfamiliar words the difference
in that extra gain was uncertain. The registered joint decision
is therefore unresolved.

The documented widths were selected by a fixed grouping rule
that already uses the letters. Their placement supplies information
about the answer. The next test removes the width vector from
the query and sums over plausible width vectors learned elsewhere.

## Frozen results

`UNRESOLVED_BOUNDARY_PLACEMENT`, `AUDIT_PASS`, freeze
`7e9aaaab4ba2daee66d4391ece4586a6a797bd73`. Gains are equal-group
bits per correct full word. The dependence column compares each
world's JOINT minus LATENT gain.

| View and cohort | Native JOINT − placebo JOINT | Native dependence gain − placebo dependence gain |
| --- | ---: | ---: |
| ZL all | +6.788162 [6.272943,7.346603] | −.907489 [−1.241384,−.592470] |
| IT all | +5.439274 [5.149439,5.741160] | −1.033863 [−1.246539,−.832046] |
| ZL novel | +9.049120 [8.158571,9.995462] | −.061668 [−.510262,.398129] |
| IT novel | +7.988441 [7.402106,8.699948] | +.111694 [−.260325,.506275] |

Native INDEPENDENT also gains +7.661358/+6.429570 overall and
+9.061564/+7.765896 novel. Its descriptive ranges are positive.
The raw scores compare different supplied width placements on
the same words. They are not predictions of boundaries or
evidence of historical unit accuracy. The comparison measures
the same conditional spelling laws and does not select the
physical grouping convention. All four support gates pass.
There are 2,146/6,289 movable words in 39/43 groups and
623/1,427 movable novel words in 36/41 groups.

All fourteen assignment and forecast hashes agree. Maximum
audit difference 4.441e-15. Producer 16.23 s and auditor
18.49 s, below 214 MB. Two exact TRAIN passes closed. No
protected result, raw transcription, images, outside input,
intermediate breakthrough.
