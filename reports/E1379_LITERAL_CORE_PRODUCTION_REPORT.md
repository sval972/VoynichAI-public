# E1379 — Stripped cores do not improve complete-word prediction reliably

4 November 2026, cycle 61 block 4. UNRESOLVED. Independent audit passed.

## Plain-language account

We compared a spelling model trained on complete words with one trained on cores stripped of leading `q` and final `y`. Both models had to predict the complete word and its length. Both used the same probabilities for attaching the two edges once the core was chosen. That isolates the effect of learning from the stripped cores.

The stripped-core model gave no reliable gain. Its unfamiliar-core estimates were negative in both transcriptions, with uncertainty ranges crossing zero. The all-word scores were close to those of the raw model.

The next check can separate prediction of core length from prediction of the glyph sequence at a given length. That will show which part of the core model contributes to the unfavorable point estimates without changing the edge rules.

## Frozen results

Equal-group CORE minus RAW gains and paired 95% ranges in bits per literal word.

| Population | ZL | IT |
|---|---:|---:|
| All words | −.000150 [−.023086, .029252] | −.008361 [−.036225, .011720] |
| Eligible cores | −.000008 [−.024337, .030937] | −.008501 [−.037366, .012539] |
| Unfamiliar eligible cores | −.083595 [−.208560, .025724] | −.058825 [−.179971, .025438] |

Both support gates passed. All 17,676 literal words were included, with 3,317 unfamiliar-core tokens. The 381 short-core words had their raw probabilities retained by both models. Neither frozen direction passed.

## Verification and limits

The raw and stripped models charge probability over all lengths. The producer propagated reach probabilities forward and the auditor integrated terminal values backward. They verified 120 normalizers with an omitted mass bound below (10^{-12}), checked that the edge probabilities match E1378, and confirmed that each whole-word score difference equals the corresponding core score difference. Production took 51.99 seconds and audit 39.48 seconds. Six registered passes are closed under freeze `f7faf8c0ce`.

The word slot and prior-edge context are supplied. The experiment compares fixed second-order spelling laws on related TRAIN transcriptions. It leaves historical word structure, language and reading unresolved and falls below the intermediate-breakthrough standard.
