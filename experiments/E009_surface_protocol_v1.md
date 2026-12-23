# E009: normalized surface prediction from variable-width units

Version 1.0, frozen 2026-09-19 before corpus fitting or outcomes. Local prospective protocol. Builds on E008's externally defined, checked mappings; no learned unit selection.

## Plain-language explanation

Both new models and the old character model will predict the same typed tokens and receive only their EVA length. The unit models must count every way their units could produce a token. We will verify on tiny artificial examples that probabilities add up to one. Then we will test whether units help prediction on separate training folios and whether generated tokens reproduce the balance of repeated and unfamiliar forms.

## Scope and fixed candidates

Same six main-train E003 views and five E005 physical-folio development folds. Preserve all sources, E008 mappings, earlier results and main holdouts. Two new configurations only: SU (independent detailed STA units) and S1P (previous STA unit plus the existing finite position bin). Compare with frozen E006 M2P character prediction and its saved generation diagnostics. No lexical mixture, segmentation search, metadata-dependent fit or hyperparameter optimization.

Use the 45/55 scoped source-specific unit inventories, including unobserved units, with fixed add-0.5 unigram smoothing. S1P backs off through previous-unit M1 to the unit unigram with strength 20 at both levels, matching the existing backoff convention. Position bin is `(start_flag, min(2, n-i-1))`, where i is the consumed **EVA codepoint** offset and n the externally supplied EVA token length. It is not the unit index or observed unit count. Fit transition counts from the canonical E008 encoding of fitting-folio tokens only. This is a fixed heuristic fitting rule, not maximum-likelihood estimation of the summed surface probability.

## Shared probability target and normalization

Each unit u decodes to a nonempty EVA spelling d(u). Let q(u|s,i,n) be the model's positive normalized next-unit distribution, with previous unit s (or start). SU ignores s/i/n. Define the total probability of exactly reaching decoded length n:

`Z(n,s)=1; Z(i,s)=sum_{u: i+len(d(u))<=n} q(u|s,i,n) * Z(i+len(d(u)),u)`.

This is the success probability of drawing units until the decoded length reaches or overshoots n, retaining exact hits. For a surface word w of length n, a forward dynamic program sums products of q over **all** unit sequences whose concatenated spellings equal w. Call that sum A(w). The normalized target is `P(w|n)=A(w)/Z(0,start)`. Positive single-character units cover the same 25-letter EVA alphabet as the character baseline, so every original-alphabet word has positive support. No EOS, observed STA count or canonical-only probability is substituted for this target.

Generation samples each next unit with conditional weight `q(u|s,i,n)*Z(i+len(d(u)),u)/Z(i,s)`, yielding exactly n decoded codepoints. Retain latent unit sequences as well as decoded surface tokens. Noncanonical latent sequences are permitted; they contribute to the same surface probability. This preserves the probability space instead of silently dropping ambiguity.

## Correctness gates and failure policy

Before corpus fitting: exhaustive small-alphabet string and latent-sequence enumeration through decoded length 6. Check total surface mass one, numerator and denominator against enumeration, canonical mass no larger than total preimage mass, multiple-preimage examples, single-character reduction to ordinary normalized fixed-length generation, normalization of conditional generation at every reachable state, unseen-unit smoothing and invalid-input refusal. Freeze software/protocol hashes at execution.

For every fold save full fitting counts, groups and probability parameters; all evaluation tokens with surface/unnormalized/canonical masses, length normalizer and preimage count; per-folio losses; capacity bounds; generation tokens and latent paths. Require exact E006 M2P aggregate reproduction (within 1e-12), identical IT views, exclusive fit/evaluation folios and train-only inputs. Verify all masses/losses with an independently implemented recurrence from saved fitting counts; exhaustively check actual fitted models for one-codepoint outputs and check every stored generated transition. Failed numerical gates stop interpretation and remain preserved under a failed version.

## Fixed outcomes

Primary score: equal-folio mean negative log2 surface probability divided by original EVA codepoints. Secondary: all-codepoint weighting. Registered paired improvements: M2P minus SU, M2P minus S1P, SU minus S1P. Retain all folio deltas and 2,000 fixed-score folio resamples (2.5/97.5 percentiles); these omit refitting uncertainty and are not population confidence intervals.

Capacity: context rows, nonzero count cells and nominal parameter bound including backoff; fixed mapping prior knowledge and unequal capacity must be disclosed. Record canonical-preimage share and multiple-preimage token counts descriptively to show whether summation matters; no selection on those diagnostics.

Generation: seeds 20261021/20261022/20261023 for each new model and view, using excluded-folio EVA token-length and line templates. Use E005's unchanged 32-replicate metric budgets and fitted-vocabulary novelty definitions on **decoded EVA strings**. Compare with preserved E006 observed/M2P diagnostics, retaining all 36 candidate pools and 5,760 candidate metric rows. Report exact latent-path replay and noncanonical path fraction; no posterior semantic interpretation. Candidate output ratios and all negative findings remain saved. No main validation/test evaluation or claims of boundary/stopping prediction.

Prediction before outcomes: grouped units may absorb short internal dependencies and improve recurrence, but may lose relative to the stronger M2P character history. Improvement is not guaranteed. Prefer a candidate only within the tested conditional prediction/diagnostic scope; a historical model or language requires independent evidence and historical controls. A failed round ends this configuration search rather than triggering immediate tuning.

## Resources and stopping

Local CPU expected 1–5 minutes, outputs below 40 MB. No GPU/Azure. Save progress at completed views and finish all checks/report/local commit before considering another experiment. Notify if measured runtime is materially longer; no unattended long training requested. Check remaining usage before a new experiment and reserve enough to complete its analysis. Every report includes a plain-language explanation.
