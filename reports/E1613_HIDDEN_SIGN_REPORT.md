_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1613 — Two neighboring signs help recover a fully hidden sign

## Plain-language account

We hid one sign inside a word and asked the forecasts to choose among
all 26 transcription signs. They knew where the sign was missing, the
word length and its position in the line. One forecast used separate
preferences from the two immediate neighbors. Another learned how the
neighbors work together. A third also looked up the whole masked word.

The joint neighbor forecast improved on the separate-flank forecast
in both transcriptions, including when the masked word had never
appeared in fitting. Its strict top-choice hits rose from 3,074 to
3,114 out of 4,082 in ZL and from 7,276 to 7,311 out of 9,622 in IT.
The full masked-word lookup did not add enough to pass its own
threshold.

This is a result about recovering one recorded sign when the rest
of the word and its position are supplied. It leaves the original
glyph inventory and any reading unresolved. Next test the same
neighbor comparison on the previously used validation roster with
the model frozen from training.

## Frozen results and verification

`PRODUCTIVE_LOCAL_INTERACTION_FOR_HIDDEN_SIGN`, `AUDIT_PASS`, freeze
`c6ee4f2d4eb29d3abfed57ded89f12c54752aa2f`. Equal-group log2 gains
per target with descriptive fixed-data group ranges.

| Witness and cohort | Joint minus Additive | Template minus Joint |
|---|---:|---:|
| ZL, all | +.034984 [.021351, .048784] | +.007309 [−.000122, .014807] |
| IT, all | +.028824 [.014663, .043182] | +.005055 [−.002127, .012927] |
| ZL, unseen mask | +.037343 [.016423, .057638] | exactly zero |
| IT, unseen mask | +.034588 [.019443, .050784] | exactly zero |

There are 4,082/9,622 targets in 42/45 groups and 1,849/3,691 unseen
masks in those same groups. The local means exceed .02 with positive
lower ranges in every primary comparison. The two readings are
related and all TRAIN data are reused. The effect is modest and
conditional on a specified recovery task. No language, translation
or certified intermediate breakthrough.

Both phases agree on exact 26-way probabilities and their digests,
original identities and ranks. Maximum resampling difference
2.776e-17. Producer 15.237 s, auditor 16.349 s, peak working set
below 192 MB. Both TRAIN passes closed. No raw, protected,
