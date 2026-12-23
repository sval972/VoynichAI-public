# E006 design brief: character rules and whole-token recurrence

Created after E005 on 2026-09-19. **Draft, not a frozen protocol and not executed.** Preserve E005 as the completed experiment; these choices are motivated by its outcomes.

## Plain-language explanation

Our best small model learned useful rules about where characters appear, but still invented too many unfamiliar token shapes. Copying complete tokens produced a more realistic amount of repetition but almost no unfamiliar shapes. Next we should test a limited combination of the two, while also asking whether extra character memory fixes the problem without copying. A better fit would improve our baseline, not translate the writing.

## Proposed bounded comparison

Reuse E005's main-training-only physical-folio folds and all six source/spacing views. No new segmentation, normalization, historical claim or main-holdout inspection. Retain the conditional fixed-length target, the alphabet and E005 smoothing values. Save all likelihoods, counts, fold memberships, generated tokens and fitted-vocabulary novelty.

Four proposed scored configurations:

1. The exact E005 M1P baseline.
2. M2P: previous two characters plus the existing finite position bin, backing off to M1P with the same previous character and bin. This tests whether the two kinds of information complement each other.
3. A fixed half-character/half-lexical mixture using M1P.
4. The same fixed mixture using M2P.

For a fitting-fold vocabulary at external length L, define p_lex(w|L) as the observed occurrence count of w divided by the number of fitting tokens of length L. The **whole-token** mixture is q_mix(w|L) = 0.5 q_char(w|L) + 0.5 p_lex(w|L). If no fitting token has length L, fall back to q_char and flag this. This remains normalized and gives positive probability to unfamiliar tokens. Generate by drawing the mixture branch once per token, not independently at each character. Use stable log-sum-exp scoring and test the probability sum on tiny alphabets. Pure LEX remains a construction-only endpoint reference.

The weight 0.5 is deliberately finite and is motivated by E005; it is not a discovered historical copying rate or an independently confirmed parameter. Do not add a weight sweep after seeing results. If future tuning is justified, reserve fitting-only inner folds and write a new protocol.

## Endpoints and checks to freeze

Primary: equal-folio mean bits per character, with character-weighted sensitivity and the three clear component contrasts (M1P versus M2P; mixture versus corresponding character-only model). Save complete folio/fold results and capacity diagnostics; predefine any fourth interaction contrast before running.

Diagnostics: all E005 occurrence/window/token budgets, fixed generation seeds, complete-pool novelty against each excluded fold's fitting vocabulary, length-fallback counts. Report both reuse and novelty even if one worsens. A mixture can move a plotted point toward observed values by construction; predictive improvement on excluded folios supplies a separate endpoint but remains adaptive development evidence.

Require normalization of both character and mixture distributions; exact unseen-token likelihoods; generation/scoring agreement; no lexical leakage; preserved token lengths; whole-folio exclusions; unchanged E005 hashes. Report fitting/evaluation support and all seeds. Reuse fixed budgets only after a short runtime/storage estimate. Notify before any extended machine-bound run; no GPU/cloud is currently indicated.

## Limits and decision gate

E006 remains model development on already explored training material. Cross-validation does not erase the adaptation to E005. It cannot establish language, meaning, real glyph units, natural stopping, paragraph structure, or historical copying. Historical controls have not undergone an analogous prediction test.

Complete one frozen four-configuration round. If neither longer contextual rules nor the fixed mixtures improves predictive loss and joint diagnostics coherently, preserve the failure and prioritize representation/layout/source audits; do not keep increasing flexibility until the plots match. If a candidate improves both, verify supported metadata strata and glyph/boundary choices before designing a main-validation evaluation. Main test remains sealed. A paper additionally needs primary-literature novelty review and defensible historical comparison.

## Independent research work still needed

- Source-backed alternative glyph/component units and genuinely independent boundary annotation; the six current image judgments remain unresolved.
- Hand × Currier × section support, missing categories and confounding audit before causal interpretation.
- A comparable historical prediction benchmark with legitimate grouping and token-boundary conventions; existing entropy exports do not automatically provide this.
- A primary-source review of positional, token-generation and copying models before calling any finding novel.
