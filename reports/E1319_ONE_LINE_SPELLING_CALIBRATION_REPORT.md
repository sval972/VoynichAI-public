# E1319 — One calibration line helps predict spelling on the rest of a leaf

4 November 2026. Cycle 49 block 4. Freeze `79731b2b96`.
Outcome `ANCHOR_SPELLING_ADVANTAGE`. Independent `AUDIT_PASS`.

## Plain-language account

We asked whether the spelling on one line of a leaf helps
decide which other leaves should share its spelling profile.
We chose that line in advance by its archived record number.
Every model received the same line and every original word
length. One model used lengths alone to group leaves, another
also used the calibration line's spelling, and the reference
grouped by the recorded Currier annotation. All three scored
only the spellings on the remaining lines.

Using the calibration spelling for grouping improved prediction
by .235 bits per scored word in ZL and .149 in IT. The gain
was clear in both transcriptions. The annotation grouping had
higher point scores, with enough uncertainty to leave open
whether the calibration rule matches it at the preset margin.
The result shows that one line can supply a useful style cue
on this previously studied training material. The two component
profiles were originally fitted using annotations on other
leaves. The result supplies no reading, historical cause or
intermediate breakthrough.

Next check whether the same calibration prediction is feasible
on the exact standing reused-validation scope. Freeze the
prediction and input boundary separately. Compare calibration
spelling with length-only grouping using identical supplied
information. The annotation reference would require evidence
outside that particular comparison.

## Frozen evidence

| EVA view | Calibration lines | Groups with scored lines | Scored lines | Scored words | Groups reassigned by the anchor |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL | 43 | 42 | 639 | 4,715 | 17 |
| IT | 45 | 44 | 1,530 | 12,327 | 15 |

| Contrast, bits per scored word | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| ANCHOR minus LENGTH | +.23479 [+.09439, +.36693] | +.14865 [+.05647, +.24205] |
| ANNOTATED minus ANCHOR | +.01479 [−.01668, +.05558] | +.05368 [−.02715, +.15673] |
| ANNOTATED minus LENGTH | +.24958 [+.09867, +.38365] | +.20233 [+.07273, +.33927] |

The comparison keeps the two groups with a single line in
the conditioning observations. They supply zero scored words.
The score is the exact likelihood of the remaining spellings
given lengths and calibration spellings, computed separately
for each partition. The selected record has the lowest source
index in its group. The order describes the archive and
does not establish writing order.

Fifteen checks and both preflights passed. Producer 3.26
seconds and auditor 3.85 seconds. The output digests agree.
All 358 derived TRAIN file passes closed. See [the protocol](../experiments/E1319_ONE_LINE_SPELLING_CALIBRATION_PROTOCOL.md)
and the exposure and closure record.
