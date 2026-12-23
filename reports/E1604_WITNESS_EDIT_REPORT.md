_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1604 — Nearby letters help predict one-edit transcription differences

## Plain-language account

We gave three forecasts a recorded word and the fact that the other
transcription differs by one edit. Each had to predict the full
alternative without knowing the edit type, its position or the other
word's length. We tested both directions on manuscript groups kept
out of fitting. One forecast used general edit frequencies, one used
neighboring letters, and one looked up changes already recorded for
the same word.

Neighboring letters improved the probability assigned to the recorded
alternative on unseen source forms in both directions. The complete
comparison still had no winner. From IT to ZL, the nearby-letter
forecast did not reliably beat the word lookup over all cases.
The observed score gains concern the relationship between two
transcriptions. They leave open what generated either reading.

The test supplied the fact of a one-edit difference. Among all
4,855 universally mapped positions, 4,665 were unchanged, 169
differed by one edit, and 21 differed by more. The next study can
ask whether the source spelling predicts whether any change occurs,
with that fact hidden.

## Frozen results

`UNRESOLVED_CROSS_WITNESS_EDIT_CHANNEL`, `AUDIT_PASS`, freeze
`f92798e75d7d4d3523ba01470919f492dd2ceeba`. Held-fold equal-group
mean differences in log2 probability per eligible edited word.

| Direction | LOCAL vs GLOBAL, all | LOCAL vs WORD, all | LOCAL vs GLOBAL, unseen source |
|---|---:|---:|---:|
| ZL to IT | .177281 [.101992, .272122] | .120784 [.025207, .231495] | .168576 [.094563, .262496] |
| IT to ZL | .192705 [.126911, .276078] | .056682 [−.061768, .174664] | .169401 [.102214, .249108] |

All 169 one-edit events span 31 groups. Unseen-source cohorts contain
139 and 150 events, each in 31 groups. Novel WORD equals GLOBAL
exactly by construction. WORD beats GLOBAL overall in both
directions with positive ranges, and beats LOCAL on familiar
IT-to-ZL forms. The positive novel contrast is a retained component
result. Neither joint outcome passes. Neither recording is a verified
original reading, and the directions share the same evidence.
No certified intermediate breakthrough.

All exact probabilities and full posterior fingerprints agree.
Maximum resampling difference 4.441e-16. Producer 6.797 s, auditor
6.438 s, peak working set below 105 MB. All four new TRAIN passes
