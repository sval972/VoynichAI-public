# E006: joint character constraints and lexical recurrence

Version 1.0; frozen 2026-09-19 before E006 outcomes. Local prospective protocol, not an external preregistration. Choices were motivated by E005; all inference is adaptive development research within main train.

## Plain-language explanation

The last experiment learned useful character rules but invented too many unfamiliar groups. Copying whole groups produced repetition but almost no unfamiliar forms. We will compare stronger character rules with a fixed half-and-half combination of character generation and copying. We will check both predictions on excluded pages and imitation-text patterns. A better fit will not translate the manuscript or identify how it was made.

## Fixed data and models

Use the six unchanged E005 ZL/IT strict/split/join views, the frozen E005 five development folds and the existing 25-codepoint EVA alphabet. Every physical-folio group, both sides and all versions, stays in one fold. Fit each view separately on four folds and evaluate the fifth. Only main-train records may enter. Existing validation/test text remains unanalyzed. Keep all exclusions, source versions, token lengths and locus boundaries. Models condition on supplied token lengths and do not predict stopping or segmentation.

Exactly four scored configurations:

- M1P: the unchanged E005 previous-character plus finite position model, with original additive 0.5 unigram and backoff strength 20.
- M2P: two preceding characters (START padded) plus the same position bin `(is_first, min(2, remaining_characters))`. Context probability is `(count + 20 * M1P_probability)/(context_count + 20)`, backing off using the same last character and position bin.
- M1P_LEX and M2P_LEX: fixed token-level mixtures, `q_mix(w|L) = 0.5*q_char(w|L) + 0.5*count_fit(w)/N_fit(L)`. Counts are token occurrences of length L in fitting folios. If that length is absent, use the corresponding character model with weight 1 and flag the fallback. No tuning of the 0.5 weight, smoothing, position bins, contexts or alphabet.

All character and mixture distributions must normalize on fixed-length strings; mixtures keep positive probability for novel strings. Compute the whole-token sum with stable log-sum-exp, not a product of per-character mixtures. Save observed-character component probabilities, component token losses, lexical probabilities, effective weights, missing-length flags, final token loss, token identity and novelty relative to the fitting vocabulary. M1P must reproduce E005 predictive scores to numerical tolerance. Save all fitting counts, including length-specific token counts.

Record context rows and nonzero character-count cells, the nominal character parameter bound, lexical type counts and `sum_L(types(L)-1)` lexical bound for mixtures. The fixed mixture weight has no fitted parameter. These are capacity diagnostics, not effective parameter estimates or equal-complexity fits.

## Predictive endpoints and registered comparisons

Primary: mean of physical-folio bits per character; secondary: total bits divided by total characters. Save every fold and folio score and fit/evaluation support. Exactly four paired improvements (baseline minus candidate): M1P−M2P; M1P−M1P_LEX; M2P−M2P_LEX; M1P_LEX−M2P_LEX. Use 2,000 whole-folio bootstrap draws of fixed out-of-fold differences, SHA seed namespace `E006-bootstrap-v1` and the same view-content fingerprint convention as E005. These are conditional resampling ranges without refitting, not population confidence intervals. No p-values.

Predictions: adding second-character memory may improve M1P; lexical mixtures may improve recurrence/novelty but can worsen predictive loss, especially on unfamiliar tokens. For a present fitting length, an unseen token necessarily pays exactly one extra bit under a 50:50 mixture. Retain all signs and all views; no selection of only favorable diagnostics. Report known/novel token counts and pooled component losses as a descriptive decomposition, with absent-length fallback tokens distinguished; no subgroup significance tests.

## Generation and diagnostics

For every excluded locus, generate its original token-length template with each of the four scored models and the E005 pure-LEX construction reference. LEX's absent-length fallback remains unigram U, explicitly distinct from mixture fallback to its own character model. Draw a mixture branch once per token; save the chosen branch, fallback flag, generated token, length, group/fold and whether it is absent from the fitting lexicon. No evaluation token may enter the lexicon.

Use seeds 20261011, 20261012, 20261013 and SHA namespaces `E006-generate-v1|view_content_fingerprint|fold|model|seed`. Generate independent streams per configuration. Sampling diagnostics use unchanged E005 helpers/E004b budgets: 32 resamples per pool, windows 512/2048 characters, within-token 128/512 occurrences per order, 256 whole tokens. Save all 96 pools (6 views × [1 observed + 5 constructions × 3 seeds]) and 15,360 metric rows. Report all models' entropy, token diversity/collision, length and novelty; collapse identical IT views only in presentation. Different seed means/ranges are descriptive, not a fitted model rejection test.

## Preservation, verification and decision gate

Before execution verify every E005 source/code/result artifact and both prior report manifests, plus the existing earlier-experiment checks. Test tiny-alphabet normalization, hand-calculated backoff, stable mixture probability, exact unseen penalty, missing-length behavior, token-level branch draws, fitting isolation and unchanged M1P. Independently reconstruct saved scores, count tables, mixtures, generation streams, pooled/subgroup summaries and all diagnostic means/ranges. Reuse earlier helpers without editing frozen code. New validation must not overwrite earlier validation artifacts; repeated verification should write no replacement of a sealed result.

CPU target 1–3 minutes for the main run; estimated artifacts below 100 MB. Checkpoint after each view; stop before another view if elapsed time exceeds ten minutes. Notify the user before execution. No GPU/Azure resources.

Complete this one four-configuration round. Do not add weights/models after outcomes. If a candidate improves prediction and recurrence/novelty coherently, next audit metadata support and glyph/boundary choices before any main-validation study. If not, preserve the failure and prioritize those audits over greater model flexibility. Historical benchmarking, primary-literature novelty review and independent image interpretation remain necessary. Include plain-language findings, limitations and next steps in the report. No historical mechanism or decipherment claim follows from these comparisons.
