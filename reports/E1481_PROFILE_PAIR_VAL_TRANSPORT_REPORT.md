# E1481 — The profile advantage carries to reused validation groups

5 November 2026, cycle 81 block 3. PROFILE_TRANSPORT,
independent AUDIT_PASS. Initial registration `a6645f2acf`,
audited model and validation freeze `3da1319d31`.

## Plain-language account

We tested whether the earlier preference for a spelling profile
shared across a line holds on other manuscript groups. A competing
model can copy or edit at most one pair of words. Both models
give each individual word exactly the same overall probability.
The comparison therefore concerns how words occur together.

The profile model predicted the recorded tails better in both
transcriptions, including words absent from its fitted TRAIN
tails. Its advantage over the sparse pair was about .147 bits per
word overall in each transcription. On unfamiliar words the gains
were .186 in ZL and .128 in IT. All registered score conditions
passed, and the separate audit reproduced the result.

These are the same 17 validation groups authorized for routine
reuse, with extensive prior exposure. The result adds a bounded
transport constraint to the model comparison. Known annotations
informed the TRAIN profile fits, while query annotations stayed
hidden. E1480's generated repeats and variants still fail their
checks. No sound values, language or reading follow, and the
intermediate-breakthrough certification standard remains unmet.

The next question is whether correlated word lengths account
for the prediction advantage. A TRAIN comparison can supply all
observed lengths to each rival, normalize its joint law correctly,
and measure the remaining spelling prediction before more models
or validation uses are introduced.

## Frozen transport scores

Equal-group bits per complete literal tail word, with paired
95% descriptive resampling ranges from 2,000 group draws.

| Stratum and contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| ALL, PROFILE−PAIR | +.146893 [+.108909, +.182407] | +.146013 [+.110470, +.181009] |
| ALL, PROFILE−IID | +.156963 [+.121435, +.192095] | +.147471 [+.114194, +.182973] |
| ALL, PAIR−IID | +.010070 [−.012240, +.033815] | +.001458 [−.012319, +.015959] |
| NOVEL, PROFILE−PAIR | +.186059 [+.096116, +.273169] | +.128032 [+.030475, +.228564] |
| NOVEL, PROFILE−IID | +.165828 [+.088686, +.241757] | +.106939 [+.024135, +.192460] |
| NOVEL, PAIR−IID | −.020232 [−.040923, +.014681] | −.021093 [−.041361, +.007230] |

PROFILE passes both comparisons in ALL and NOVEL in both witnesses,
with point gains above .01 and positive lower endpoints. PAIR's
gain over IID remains unresolved. All negative components remain
in the frozen output. No alternate weighting or subset was used.

| Evaluation population | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Original lines | 307 | 702 |
| Literal tail words | 2,022 | 5,130 |
| Words absent from fitting tails | 536 | 980 |
| Physical groups, ALL / NOVEL | 17 / 17 | 17 / 17 |
| Observed tail glyphs | 10,962 | 26,562 |

Both support gates passed before any scores. Complete lengths
were predicted as part of each word. Tail counts were supplied.
The actual first word was absent. The q/base fields reconstructed
the tails, while incidental y/role fields supplied no feature.
Source identities and original roles remain unchanged.

## Model freeze, verification and limits

The full fits used the same eligible 682/1,575 TRAIN lines and
the exact E1480 construction. Fitting on all TRAIN replaces its
fold exclusion for this transport, with no validation fitting.
The independently produced model bundles were byte-identical,
SHA256 `b80fb4ba0cc4c67317472bccbd8cc08bd62ac5442d37de5cfdb5c050868328fa`.
Their hashes, complete parameters, vocabulary and standing-scope
application were committed before protected access.

The audit rebuilt the fits and independently parsed the authorized
ledgers, verified identities before body decode, recomputed full
replacement probabilities and profile prefix sums, and used the
separate group resampler. All 1,009 line identities, novelty flags,
scores and summaries agreed. TRAIN producer/auditor took 2.98/1.87
seconds and validation took 2.41/2.43 seconds.

Six TRAIN input passes, two phase-owned frozen-model input reads
and four protected ledger passes are verified and closed. Each
auditor's ordinary owned-output comparison is separately recorded.
The earlier closed scopes and original failed runs remain intact.
Protected access stayed within the standing two-ledger scope.

The two transcriptions overlap. Their agreement supplies related
robustness views. The reused validation groups and adaptive research
history limit confirmation and novelty. The result favors a specific
dependence structure under fixed conditional laws, while its causal,
physical and semantic interpretation remains open. The prior TRAIN
generation failure continues to limit the model's adequacy.

[Protocol](../experiments/E1481_PROFILE_PAIR_VAL_TRANSPORT_PROTOCOL.md) · Closure
