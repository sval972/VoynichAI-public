# E011 design brief: predict across a token boundary

Created after the E010 numerical run, 2026-09-19. Draft, not frozen or executed; proceed only after E010 independent verification and report seal.

## Plain-language explanation

Our existing models begin each token without knowing what the previous token ended with. E010 asks whether they miss a real relationship there. The next test should check whether remembering that ending improves predictions on pages excluded from fitting. It should also account for token lengths and simple line positions, so that an improvement is harder to explain by those features alone. This would improve our description of the writing, without supplying meanings.

## Narrow candidate round

Retain the five physical-folio folds inside main train and the same six eligible views. Keep the E006 M2P within-token probabilities unchanged. Compare a small fixed set of replacements for the first-character distribution of non-initial tokens; leave the first token of each locus unchanged. Score original EVA strings with supplied EVA lengths for all candidates.

Proposed hierarchy: M2P baseline; a context-only first-character control using capped previous/current lengths and coarse token position in its locus; a candidate additionally using the previous token's final EVA codepoint; a separate candidate using its final canonical source-specific STA unit. Freeze exact bins, smoothing/backoff, support, fitting counts, seed set, contrasts and output budgets before fitting. Use positive normalized distributions; do not fit a free lexicon or search smoothing strengths. All counts must exclude the evaluated folio.

Teacher-forced prediction may use the preceding observed token, since it precedes the target; this is an autoregressive conditional predictor, not reconstruction of missing text. Report bits per non-initial first character as well as full-surface bits per codepoint, equal-folio primary and boundary/codepoint-weighted sensitivity. Isolate candidate-minus-context-control differences to address length/position explanations. Unseen contexts must back off explicitly. A control could win or contextual smoothing could hurt; retain every result.

Generate complete loci left to right using each candidate's own previously generated ending, not the observed ending. Preserve only the existing locus/length templates. Reuse the E010 edge diagnostic and E006 repetition/novelty diagnostics on generated surface forms; keep all three seeds. This tests whether the improvement translates into a broader signature without introducing token identities into the new context.

## Limits and decision

This is adaptive development following known edge-coupling prior art. No main validation/test evaluation or new claim of novelty. It does not settle space interpretation, historical units, language, cipher family, direct causal dependence, hand or section confounding. A statistical gain on training-development folds must eventually survive a frozen broader comparison and source-image checks. After this one bounded round, prioritize mechanism/source validation over repeatedly adding context depth.
