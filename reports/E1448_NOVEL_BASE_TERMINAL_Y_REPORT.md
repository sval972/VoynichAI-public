# The following q did not improve terminal-y prediction on unfamiliar bases

4 November 2026. Cycle 75 block 4. E1448 frozen at `3fe2bdf4ba`.
UNRESOLVED, AUDIT_PASS.

## Plain-language account

The known boundary cue predicts an initial `q` from a preceding
`y`. We asked whether the next word's `q` also improves
prediction of terminal `y` when the preceding spelling was
absent from the other training folios. Both forecasts knew the
last sign of the preceding word after stripping its optional
`y`, both stripped lengths, and word position. Only one
forecast knew whether the following word started with `q`.

The extra cue lowered the average score in both transcriptions.
The loss was clear in IT. ZL's interval crossed zero, so the
joint result remains unresolved. The comparison supplies no
gain on unfamiliar preceding spellings under the frozen model.
It also does not resolve the earlier fixed-spelling reassignment
question, which stopped before saving a result.

## Observations

Scores are Q minus BASE, in bits per supported target with
equal physical-group weights and paired 95% resampling intervals.

| Witness | Unfamiliar eligible | Supported (groups) | Supported terminal y / following q | Gain and interval | Seen-base pooled gain |
|---|---:|---:|---:|---:|---:|
| ZL | 1,199 | 623 (39) | 346 / 136 | −.01389 [−.03295, .00298] | −.00483 |
| IT | 2,277 | 1,468 (42) | 701 / 287 | −.02972 [−.06466, −.00467] | −.00654 |

Both support gates passed. The seen-base pooled column is
descriptive and does not test a seen-versus-unfamiliar difference.
There were 36 empty-remainder exclusions. The audit reproduced
all 17,676 original junction identities, 2,091 supported unfamiliar
scores and 8,539 supported seen scores. Four exact TRAIN passes
closed. The full-size owned archive qualified at 2,462,671
uncompressed bytes. The audit archive used 1,119,743 bytes.
The E1447 original failure remains unchanged.

## Inference and next decision

The observed loss can arise when estimating separate
probabilities from smaller groups. It does not establish a
reverse spelling rule or contradict the earlier evidence for
the forward conditional cue. The two forecasts also condition
on different evidence from earlier q-target studies. No
intermediate breakthrough.

Screen a different question about the joint occurrence of both
signs. At junctions with a new pairing of individually familiar
stripped spellings, compare independent y and q flags with a
coupled law that preserves those same individual probabilities.
A transferable boundary interaction predicts a joint gain
without an attested pair. A model tied to repeated spelling
pairs predicts no gain there. Check E1378's same-word coupling,
E1386/E1387 and prior recurrence studies before freezing.
This would test a normalized joint distribution and would
avoid inferring direction from two differently controlled forecasts.
