# E330: limited native prediction gains depend on fallback probabilities

Independent arithmetic audit PASS; 5/5 registered gates PASS. This is a separately registered four-group engineering pilot on reused TRAIN material. The original E329 five-fold readiness failure is unchanged. [Protocol](../experiments/E330_four_group_backoff_pilot_protocol.md); [independent validation](../results/E330/v1/validation.json).

## Scope and support

Only f69/f80/f88/f95 are eligible under the full frozen documentary exclusion union. Strict ZL and IT are separate, related transcription witnesses. Original split/fold/row/role/version fields are preserved. Metadata eligibility is applied before selecting token features. Of 11,290 archived TRAIN references, 1,959 enter this pilot and 9,331 receive metadata-only exclusion receipts. Native validation/final text, images and old fitted scores are unused. Original tokenization and wholebench-token exclusions remain unchanged.

| Witness | f69 | f80 | f88 | f95 | Token occurrences containing f/p |
|---|---:|---:|---:|---:|---:|
| ZL_strict-v1 | 26 | 349 | 99 | 158 | 33 |
| IT_strict-v1 | 35 | 740 | 237 | 315 | 56 |

The gate required at least three groups with 25 tokens and ten marked occurrences in each witness, before any fitting. All four groups remain; no favorable subset selection. Counts are token occurrences, not independent people, pages or glyph identities. ZL has 632 tokens; IT has 1,327. Both means below use all four nonempty groups; f69 is particularly small.

## Fixed comparison and observations

Hold out each physical group in turn within each witness. Refit all five original E263 mappings using both original additive order-two alpha1/10 EOS and E328 role-unigram/last-one/last-two backoff with strength20. No tuning grid or winner adoption. Eighty models generate token lengths, charge original spellings through the same normalized Beta1/2 channel and use only other permitted groups for fitting. Original five-fold labels remain metadata; this is a different evaluation design.

ZL_strict-v1: RAW token loss decreases by 1.121433 bits/token (8.06%); equal-group decrease 1.097188. Allograph A/B token gains over their matched RAW decrease from 0.210461/0.189335 to 0.077710/0.083395. Both residual gains remain positive.

IT_strict-v1: RAW token loss decreases by 0.671979 bits/token (5.38%); equal-group decrease 0.662718. Allograph A/B token gains over their matched RAW decrease from 0.112189/0.110627 to 0.030281/0.037473. Both residual gains remain positive.

### ZL_strict-v1

| Model | Token mean bits | Equal-group mean bits | Bits/original character | Canonical bits/token | Spelling bits/token |
|---|---:|---:|---:|---:|---:|
| ADDITIVE_RAW | 13.918297 | 13.898598 | 2.724176 | 13.918297 | 0.000000 |
| ADDITIVE_ABBREV_A | 13.811692 | 13.741030 | 2.703311 | 13.720633 | 0.091060 |
| ADDITIVE_ABBREV_B | 13.816046 | 13.758794 | 2.704163 | 13.726578 | 0.089468 |
| ADDITIVE_ALLOGRAPH_A | 13.707836 | 13.685453 | 2.682983 | 13.469278 | 0.238558 |
| ADDITIVE_ALLOGRAPH_B | 13.728962 | 13.723374 | 2.687118 | 13.500860 | 0.228102 |
| BACKOFF_RAW | 12.796864 | 12.801410 | 2.504682 | 12.796864 | 0.000000 |
| BACKOFF_ABBREV_A | 12.767916 | 12.749434 | 2.499016 | 12.676856 | 0.091060 |
| BACKOFF_ABBREV_B | 12.788937 | 12.775113 | 2.503130 | 12.699468 | 0.089468 |
| BACKOFF_ALLOGRAPH_A | 12.719154 | 12.738796 | 2.489472 | 12.480596 | 0.238558 |
| BACKOFF_ALLOGRAPH_B | 12.713469 | 12.747015 | 2.488359 | 12.485367 | 0.228102 |
### IT_strict-v1

| Model | Token mean bits | Equal-group mean bits | Bits/original character | Canonical bits/token | Spelling bits/token |
|---|---:|---:|---:|---:|---:|
| ADDITIVE_RAW | 12.479771 | 12.883191 | 2.549755 | 12.479771 | 0.000000 |
| ADDITIVE_ABBREV_A | 12.375550 | 12.734433 | 2.528461 | 12.293156 | 0.082394 |
| ADDITIVE_ABBREV_B | 12.398346 | 12.743686 | 2.533119 | 12.312128 | 0.086218 |
| ADDITIVE_ALLOGRAPH_A | 12.367582 | 12.786168 | 2.526833 | 12.156265 | 0.211317 |
| ADDITIVE_ALLOGRAPH_B | 12.369144 | 12.788040 | 2.527152 | 12.161754 | 0.207390 |
| BACKOFF_RAW | 11.807792 | 12.220474 | 2.412462 | 11.807792 | 0.000000 |
| BACKOFF_ABBREV_A | 11.786855 | 12.176455 | 2.408184 | 11.704461 | 0.082394 |
| BACKOFF_ABBREV_B | 11.795055 | 12.181596 | 2.409860 | 11.708837 | 0.086218 |
| BACKOFF_ALLOGRAPH_A | 11.777511 | 12.196019 | 2.406275 | 11.566194 | 0.211317 |
| BACKOFF_ALLOGRAPH_B | 11.770319 | 12.192435 | 2.404806 | 11.562928 | 0.207390 |

Lower bits mean better predictive compression of original surface strings under the declared model. A percentage reduction in this loss is not a percentage deciphered or translated. Group scores and model context counts retain denominators and all fixed candidates.

## Audit and registered gates

- witness_token_support_pass: **PASS**.
- all44_fixtures_models_probabilities_exact: **PASS**.
- BACKOFF_RAW_improves_both_means_both_witnesses: **PASS**.
- all_allograph_gains_shrink_both_means_both_witnesses: **PASS**.
- operational_900seconds_peak1GiB: **PASS**.

The independent oracle directly rebuilds memberships, count tiers, channel tables and EOS bounds. It checks exact Fractions without importing fitted-model probability functions, and Decimal64 logarithms against every per-token loss. 80 models, 58,770 exact probability terms and 14,420 conditional rows checked; maximum numeric loss difference 4.26e-14 bits. All 44 inherited scientific fixtures pass. Producer 4.004s / peak 135.79MiB. Independent numerical 28.141s / total 72.341s; 36,458 prior bindings intact. Both guards closed without physical disk events. CPU only; no GPU/Azure/publication/contact/reset.

## Interpretation, limits and next step

**Observation:** shared fallback improves RAW in both witnesses and both weightings; both fixed allograph gains shrink. **Inference:** some earlier apparent representation advantage is consistent with sparse-context probability estimation. **Hypothesis still open:** two physical signs may or may not be interchangeable, or may encode abbreviations. The remaining gain does not discriminate those explanations. This experiment neither proves sparse estimation is the only cause nor proves the physical signs are equivalent.

Four reused TRAIN groups and correlated witnesses cannot establish broad manuscript generalization. The constants are fixed design choices, not historical parameters or exact capacity matching; no significance claim. E263/E264 original negative results and E329 original five-fold failure remain. No language, sound, cipher, lexical interpretation or translation is established. E327 wrong-channel confidence/refusal failure is a separate unsolved calibration problem.

Next qualify a more economical refusal alternative without threshold/sample tuning, then require fresh, different controls before claiming power. Seek independent physical/historical and semantic constraints rather than another native smoothing/mapping grid. Preserve this limited pilot and its residual ambiguity in the next internal paper edition.

## Plain-language explanation

**Question.** Do some character explanations look better because the prediction model struggles with rare sequences?

**Approach.** Use four permitted manuscript page groups. Predict each group from the other three, compare the same five character explanations, and give every model the same sensible fallback for scarce examples. Count both the predicted letters and the cost of choosing their actual spelling.

**Findings.** Better fallback helps both transcriptions. Treating the proposed sign pairs as variants still helps a little, but its advantage becomes smaller. Independent calculations reproduce the results.

**Limitations.** This improves prediction, not reading. The sample is small and already used for research. We still do not know whether the handwritten signs share a sound, represent abbreviations or have another role.

**Next step.** Improve tests that can expose a wrong explanation, and look for independent historical or physical evidence that can distinguish the remaining possibilities.
