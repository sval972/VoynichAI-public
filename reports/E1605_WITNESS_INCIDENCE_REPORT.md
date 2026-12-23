_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1605 — Sign profiles do not improve forecasts of when readings differ

## Plain-language account

The previous forecasts were told an edit had occurred. We removed
that clue. The forecasts saw the source spelling and its position
and lengths. They had to say whether the other transcription would
give any different spelling at the same matched word position.
We compared a length-and-role baseline, a model using the signs
inside the source word, and a lookup for previously seen words.

The sign profile assigned less probability to the recorded outcome
than the length-and-role baseline in both directions. It also did
worse when scored on changed words alone. The word lookup did
slightly better on unchanged words, but did worse on changed
words. There was enough support to test both directions and
unseen forms. Neither proposed advantage passed.

The earlier finding about what a one-edit difference looks like
still stands. It supplies no way to predict when a difference
occurs. This test is conditional on a secure match between the two
recordings and evaluates no historical correctness. Park this
transcription-model comparison. The next study will return to a
manuscript mechanism question about how signs combine inside words.

## Frozen results and verification

`UNRESOLVED_DISAGREEMENT_INCIDENCE`, `AUDIT_PASS`, freeze
`6a39a2f7b55876bcfabd99961b3fb9128c2ce02f`. The 4,855 mapped positions
in 43 groups include 4,665 unchanged, 169 one-edit and 21 multiple-edit
observations. All 190 changed positions span 32 groups. Novel changed
sets contain 92 and 89 positions, each in 27 groups.

| Direction and cohort | PROFILE minus SHAPE [95% range] | WORD minus SHAPE [95% range] |
|---|---:|---:|
| ZL to IT, all | −.150302 [−.193312, −.111877] | −.002872 [−.009330, .003228] |
| IT to ZL, all | −.122828 [−.157521, −.090416] | −.003018 [−.008561, .002317] |
| ZL to IT, changed | −1.375513 [−1.857402, −.875881] | −.186593 [−.400484, −.004362] |
| IT to ZL, changed | −.877024 [−1.479660, −.181929] | −.236687 [−.357296, −.126337] |
| ZL to IT, novel changed | −.401558 [−1.138776, .275008] | exactly zero |
| IT to ZL, novel changed | +.224863 [−.582859, 1.047249] | exactly zero |

These are held-fold equal-group log2 differences per position and
fixed-data group ranges. WORD equals SHAPE exactly on unseen source
types. The negative profile result applies to the particular independent
letter product and its frozen smoothing. No population calibration,
language, or certified intermediate breakthrough follows.

All source identities and exact binary probabilities agree. Maximum
resampling difference 4.441e-16. Runtime 4.258 and 3.917 seconds, peak
working set below 121 MB. Four exact TRAIN passes consumed and closed.
