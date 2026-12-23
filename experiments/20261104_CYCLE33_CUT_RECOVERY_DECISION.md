# Cycle 33 — Does better glyph prediction also help recover the recorded cuts?

E1235 preserves every glyph and every line's word-length inventory
while changing most interior fitting cuts. Its original annotations
improve conditional glyph prediction in both directions. The reverse
gain persists under the control and the directional interaction is
unresolved. E1226 found a spacing advantage for a different model
contrast with the first word supplied. E1227 found that this did not
translate into reliable exact decoding. The current question is
whether the original fitting cuts help infer the complete recorded
mask without supplying the first word or count.

| Candidate | Distinguishing predictions | Decision |
| --- | --- | --- |
| Score complete recorded spacing under both frozen fitting policies | If the original annotation contributes boundary-specific information, its model should assign more conditional probability to the recorded cuts. If its advantage concerns glyph strings with little corresponding mask information, the comparison should be weak or absent. | Select. A likelihood ratio separates the model's probability for the glyph string from its probability for the recorded segmentation. |
| Increase or vary the number of shuffled fitting policies | Another control may produce a different directional score. | Park. A new permutation alone supplies little evidence about the mechanism or historical units. |
| Match disputed breaks in the two transcription witnesses | Transfer on matched strings could distinguish annotation-specific predictions from agreement across views. | Defer pending the exact mask comparison. A verified cross-witness locus join and enough matched disagreements would be separate requirements. |

Use the unchanged E1234 and E1235 fits and matching cohort in both
directions. Given the full unspaced lines of a leaf, score the joint
posterior of all recorded masks. Compute the exact glyph-and-mask
numerator from the recorded cuts and the frozen shared count law.
Use the sealed unrestricted E1234 and E1235 evidence as the
denominator. No observed cut, first word or count is supplied to
prediction. Use the count-specific unrestricted score as a secondary
decomposition if feasible, keeping the actual counts outside the
primary predictor. Reconstruct original and permuted training
annotations only in off-group folds, keeping query annotations fixed.

A positive result would support inference of the transcription
breaks under these models. It would leave physical word boundaries,
lexical status, readings and meanings unresolved. Specify a joint
margin across both directions and witnesses before reading new
study inputs. Qualify the mask numerator by exhaustive sum over
toy masks, verify the count prior and reproduce the unrestricted
archive identities. Use exact eligible TRAIN frames and sealed
numeric archives. No scope opens with this decision.
