# E339: original-boundary natural-word context contrast

Independent audit PASS; 5/5 registered source/support/arithmetic gates PASS. **These gates establish a valid contrast, not an improvement by the edit model.** In the selected Latin and English material, LOCAL worsens prediction relative to ENDING; its average difference from the matched POOL is near zero and negative. No manuscript pairs or copying attribution enter this study. [Protocol](../experiments/E339_natural_causal_context_contrast_protocol.md); [validation](../results/E339/v1/validation.json).

## Sources, boundaries and fixed fitting

Reuse E087 FIT-only source spans with their unchanged ASCII26 normalization. Fixed metadata selection takes Latin books14,28,30,23 and English entries230,304,134,090 from the first four E212context-fit groups. No group is replaced or selected according to model loss. Original surfaces, paragraph hashes, token IDs, offsets, delimiter characters and role assignments remain bound to source records. No canonical23 conversion or reconstruction from character-only messages is used.

An eligible pair is an immediate word/delimiter/word triple: both words eligible and not hyphen-adjacent, a nonempty whitespace-only delimiter, consecutive span indices and matching offsets. Punctuation, ineligible words, paragraphs and groups are never bridged. The 34,204 eligible original pairs in the selected groups are archived. Fixed quotas use the first256pairs per fitting group and first128per evaluation group; the shorter English entry304has190fitting pairs and is not padded. All eight groups meet the preregistered25-pair gate.

Each of eight leave-one-group-out fits uses only the other three selected groups. The previous-word pool consists precisely of fitting-pair parent occurrences. Held-group target words and previous contexts enter no parameter counts or pool; the actual observed previous word may condition its own prediction. These sources are already exposed development material, and evaluation rows can belong to other fits' training groups. This is a bounded cross-validation contrast, not fresh confirmation or protected source evaluation.

Predictors retain E336/E337 actionalpha1/2, characteralpha1/10, endingstrength20 and word-level edit weight1/4. All five word densities (RAW,ENDING,EDIT,LOCAL,POOL) include generated stopping/length. LOCAL and POOL share ENDING when length/ending strata have no fitting support. All rows, novel/known parents and frequency weights remain.

## Observations

Positive gain means lower prediction loss for LOCAL. Losses and differences are descriptive bits per complete target word; they are not translation percentages.

| Source | Evaluation pairs | Supported pairs | RAW bits/word | ENDING | LOCAL | POOL | LOCAL gain over ENDING | LOCAL gain over POOL |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| LA | 512 | 495 | 20.987304 | 21.104345 | 21.426506 | 21.416410 | -0.322160 | -0.010096 |
| EN | 512 | 494 | 15.937205 | 15.970570 | 16.186393 | 16.182444 | -0.215823 | -0.003949 |

| Source group | Fit pairs | Evaluated | Supported | LOCAL gain over ENDING | LOCAL gain over POOL |
|---|---:|---:|---:|---:|---:|
| LA 14 | 768 | 128 | 123 | -0.358543 | -0.019412 |
| LA 28 | 768 | 128 | 126 | -0.349079 | -0.027305 |
| LA 30 | 768 | 128 | 119 | -0.288356 | -0.011573 |
| LA 23 | 768 | 128 | 127 | -0.292664 | 0.017906 |
| EN entry:230 | 702 | 128 | 122 | -0.115516 | -0.024038 |
| EN entry:304 | 768 | 128 | 124 | -0.300017 | -0.007386 |
| EN entry:134 | 702 | 128 | 126 | -0.220496 | 0.007430 |
| EN entry:090 | 702 | 128 | 122 | -0.227264 | 0.008197 |

Each group has128evaluation pairs, so token-weighted and equal-group means coincide up to binary64 summation rounding. Full grades preserve both calculations, standalone EDIT, all support and group values. There are495/512supported Latin pairs and494/512English pairs. Seventeen Latin and18English pairs use common fallback. Known/novel supported parents are222/273Latin and365/129English. No selected group is discarded for poor prediction. Small positive LOCAL-over-POOL differences in individual groups remain; none reaches the preregistered descriptive0.05bit comparison margin. No null-significance or copying test is claimed.

Registered gates:

- all8_fixed_source_groups_ge25: **PASS**.
- all_original_references_fit_counts_released_probabilities_10_fixtures_exact: **PASS**.
- all_target_rows_common_fallback_positive_EOS_retained: **PASS**.
- supported_ge25_in_ge3groups_each_language: **PASS**.
- operational_producer1200_independent1800_peak1GiB: **PASS**.

## Audit, inference and limits

All original triples/selection references/fitting alignments/tie counts/action/emission/ending/source/pool counts agree. Independent backwards edit-path sums and source/EOS/ending calculations reproduce 5,120exact densities across1,024evaluation pairs. Ten scientific fixtures cover whitespace, punctuation, excluded words, hyphens, no paragraph bridging, continuity errors, closed roles, unchanged26letters and input retention. The auditor imports neither the pair extractor nor producer probability implementations. Rounded bit summaries agree within1e-8; exact probabilities remain saved. Producer24.976s/peak252.44MiB; independentmath23.386s/total68.062s. 37,019prior bindings intact. Both guards closed without physical disk events.

The selected natural sources do not reproduce the deliberate full-word-edit control's large advantage. This is an observed model contrast, not proof that natural language never has this signal or never uses copying. Grammar, morphology, topic, repetition, source-specific vocabulary and finite fitting remain possible confounds. The corpus populations, alphabets and token normalizations differ from the two-letter toys and manuscript; do not treat their raw loss differences as calibrated causal evidence. EOS/character smoothing and the heuristic alignment are fixed, limited choices.

E338's sensitivity/specificity controls and this source contrast allow a separately registered narrow manuscript predictive question once pending E334/paper/documentary gates close. It can test full-word predictive information beyond length/ending/frequency, with all four eligible TRAINgroups/witnesses retained and its own pair-support gate. A result cannot identify nonsemantic generation, sounds, language or meanings. No natural-source quota/weight/group grid follows. CPUonly/no native text/images, GPU, Azure, publication, researcher contact or reset. Preserve E329five-fold FAIL and old native/historical negatives.

## Plain-language explanation

**Question.** Does the same comparison show a copying-like advantage in selected ordinary Latin and English text?

**Approach.** Keep real word boundaries. Learn from three groups and predict a fourth using the same fixed models as the artificial controls. Compare the actual previous word with a pool matched for size, ending and frequency.

**Findings.** The edit component makes predictions worse than the ending-based model in both sources. The exact previous word contributes almost no average advantage over the matched pool.

**Limitations.** These are two selected, previously studied sources. Meaningful language can still have neighboring-word patterns, and a different result in Voynich would not prove copying.

**Next step.** Finish the current refusal study and paper, then test the same narrow prediction question on eligible manuscript training pages with its own support gate.
