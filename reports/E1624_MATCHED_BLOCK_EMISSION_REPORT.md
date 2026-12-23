_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1624 — Whole-piece learning predicts better, but misses the joint generation test

## In plain language

All three models received the length of each grouped piece and its
position, then had to guess every letter. The models gave the same
odds to each letter at each position. The strongest predictor learned
which letters occur together inside a piece. It predicted words better
in both recordings, including words it had never seen in training.

The same model came closest to the unusual literal `i` run pattern
when it generated new words. It reproduced that pattern within the
registered tolerance in ZL. In IT it fell short by about .058, just
above the .05 tolerance. All three models generated too few repeated
or one-sign-different neighboring words. Better spelling forecasts
therefore leave the full production question open.

The models received the actual piece lengths and layout. This is
evidence that letter choices within those recorded pieces cohere
beyond their separate frequencies and the tested shared regime.
It does not identify physical writing units or interpret text.

## Frozen results

`UNRESOLVED_MATCHED_BLOCK_EMISSION`, `AUDIT_PASS`, freeze
`a10f6c387acb7c1943a6b719b8f39346d4639462`. The prediction
flag passes and both the duration and adjacency flags fail.
Equal-group log gains in bits per whole retained word follow.

| View and cohort | JOINT − LATENT | JOINT − INDEPENDENT |
| --- | ---: | ---: |
| ZL all | +.35958 [.31227,.41396] | +.39879 [.35145,.45127] |
| IT all | +.36512 [.32625,.40373] | +.40122 [.36069,.44397] |
| ZL novel | +.67354 [.56019,.78958] | +.74772 [.62949,.86878] |
| IT novel | +.77541 [.69591,.86335] | +.86465 [.77010,.96992] |

All eight frozen predictive comparisons pass. There are
5,000/12,676 words in 43/45 groups, including 1,300/2,557 novel
words. Multi-sign piece support is 3,373/8,354 words overall and
969/1,871 novel. The comparisons match exact single-letter marginals
and, for JOINT and LATENT, their shared empirical regime weight.

| Diagnostic | Native ZL | JOINT ZL median | Native IT | JOINT IT median |
| --- | ---: | ---: | ---: | ---: |
| i S2 | .71373 | .68751 | .72094 | .67153 |
| i S3 | .02934 | .02193 | .03421 | .02270 |
| i D | .48007 | .45013 | .48554 | .42749 |
| Adjacent exact repeats per 1,000 | 11.99 | 1.72 | 11.24 | 2.04 |
| Adjacent one-substitution pairs per 1,000 | 20.69 | 11.71 | 21.23 | 11.54 |

LATENT gives i D .40048/.38279, and INDEPENDENT .35621/.36180.
Both alternatives miss the frozen i D comparison in each reading.
The better JOINT value misses in IT. Both adjacency diagnostics
strongly miss for all laws in each reading. These conditional
generators sample piece contents independently of neighboring pieces
and words. Their outputs need not re-encode into the same pieces.
No general impossibility, accepted production rule, physical units,
language, meaning or certified intermediate breakthrough.

All 234 generation hashes, exact probabilities, group histograms
and original identities agree. Maximum audit difference 4.441e-16.
Producer 44.27 s, auditor 37.73 s, under 160 MB. Two exact TRAIN
passes closed. No raw, protected, images, outside input, earlier
