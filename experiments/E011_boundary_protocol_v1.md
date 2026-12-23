# E011: conditional first-character prediction across tokens, v1

Frozen before fitting or E011 outcomes, 2026-09-19. E010 is verified and committed; original E011 draft remains unchanged.

## Plain-language explanation

We test whether knowing the previous token's ending improves prediction of the next token's first character on folios excluded from fitting. We first account for simple token-length and line-position information, then add the ending. Everything inside the token keeps the existing M2P rules. New artificial lines must use their own previous output, and must be checked for both neighboring-edge association and token reuse. This is a structural prediction test, not translation.

## Scope and four fixed configurations

Same six unchanged eligible ZL/IT training views and five E005 physical-folio development folds. No main validation/test statistics, corpus expansion, new exclusions, smoothing search or adaptation after outcomes. All surface scores are on original EVA strings conditional on their supplied original lengths and locus token counts. IT policy copies are not independent replications.

M2P is the preserved E006 baseline, alpha 0.5 and backoff strength 20, on the fixed 25-codepoint alphabet. Fit on all tokens of fitting folios. For every model, all characters after the first in a token and every first token of a locus use unchanged M2P. Other models replace only the first-character distribution of non-initial tokens:

- CTX: key K=(min(3, previous EVA token length), min(3, current EVA token length), role). Role is 'second' if zero-based token index j=1, else 'last' if j=k-1, else 'middle'; second takes precedence for two-token synthetic lines. Fit K/first-character counts on non-initial fitting tokens only. q_CTX(c|K)=(N_Kc+20*q_M2P(c|empty prefix,current length))/(N_K+20).
- EDGE_EVA: add previous token's last EVA codepoint e. q_EVA(c|K,e)=(N_Kec+20*q_CTX(c|K))/(N_Ke+20).
- EDGE_STA: same hierarchy, but e is the final canonical detailed STA unit of the previous completed token, with the E008 source-specific map. Output remains an EVA first character; no latent-sequence normalization is needed because the context is known before this output. There is no transformation of the current prediction target.

All counts are occurrence counts; zero-count contexts exactly back off. No whole-token lexicon probability, extra edge history, parameter tuning, extra model variants or contextual use of the target's content. Observed previous tokens in scoring are teacher-forced autoregressive history, not future information. Generation uses its own completed previous token. Information from true token lengths and total line token count is supplied in all models; these do not predict spacing or stopping.

## Endpoints and contrasts

For each evaluated folio/model save full EVA negative log likelihood, codepoints, tokens, non-initial first-character loss and boundary count. Primary: equal-folio mean bits per non-initial first character (boundary); report equal-folio full-surface bits/codepoint and boundary/codepoint-weighted means as sensitivities. Save raw first-character probabilities/context support for every prediction. M2P full-surface scores must reproduce E006 exactly within floating tolerance.

Four paired contrasts, baseline loss minus candidate loss: M2P–CTX, CTX–EDGE_EVA, CTX–EDGE_STA, EDGE_EVA–EDGE_STA. For both equal-folio endpoints retain all per-folio differences and 2,000 fixed-score folio resamples; RNG seeded('E011-bootstrap-v1', observed_view_fingerprint, baseline, candidate), use the same resampled group-index draws for the two endpoints. Report 2.5/97.5 percentiles by the existing quantile helper. These omit refitting and are descriptive conditional ranges, not population confidence intervals or corrected significance tests. No p-values. Save context support/unseen-backoff counts and nominal extra parameter bound (24 per observed conditional row, including needed backoff levels); disclose correlated candidate capacities.

Prospective expectation: adding previous-ending context improves boundary prediction beyond CTX and restores part of E010 coupling. No predicted EVA/STA winner. CTX may itself improve over M2P; all failures and counterexamples retained. Improvement does not identify a direct historical cause because other correlated context can remain.

## Generation and diagnostic budgets

Three new seeds 20261031, 20261032, 20261033 for CTX/EDGE_EVA/EDGE_STA, nine pools per view (54 total). For each fitting fold/model/seed initialize seeded('E011-generate-v1', observed_view_fingerprint, fold, model, seed); visit excluded loci in preserved order, tokens and characters left to right. Draw one random value per output character using ascending alphabet cumulative probabilities. Retain all generated loci, original lengths, novelty vs fitting vocabulary, and fit/fold provenance. M2P comparator uses the preserved E006 three seeds rather than rerunning it.

Apply unchanged metric_samples to all decoded EVA generation pools: 32 fixed replicates and its exact budgets, observed/M2P comparator diagnostics reused from E006. Apply E010 edges/MI/reference to both EVA and canonical STA, with its 100 replicates, namespace and right-edge permutations unchanged. Save each new original/randomized joint table and all per-replicate MI values, every summary and observed-minus-generated difference. Existing observed/M2P summaries from E010 are references, not re-estimated. No seed selection; ranges across three seeds are not confidence intervals.

## Checks, preservation and next decision

Before run: synthetic finite-alphabet full-locus normalization, hand-calculated hierarchy/backoff, unchanged within-token probabilities, initial-token/locus isolation, context-only feature access, unseen contexts, own-history generation replay and train-fold exclusion. Independent verifier reconstructs all fit counts, every first/full score from saved counts, every generated character, all metrics and edge-permutation counts, contrasts/resamples and source hashes. Use separately verified canonical mappings for original/generated contexts. Preserve all prior protocols/artifacts. Pin every relevant input/code/protocol and runtime; refuse existing output directory; checkpoint completed views and save failure details. Reports include plain language and figures get visual review before sealing.

Expected analysis plus full replay 10–15 CPU minutes, under 100 MB; no GPU/Azure. Notify before launching. Do not interpret invalid results. After this one bounded context round, prioritize historical/source-mechanism validation rather than simply increasing context depth. Main holdout confirmation, independent images, a meaningful historical comparator and publication novelty assessment remain future work.
