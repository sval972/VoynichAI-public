# E005 design brief: character constraints and token reuse

2026-09-19. Draft, not executed or frozen. Motivated by E004b: a first-order Markov construction approaches one within-token conditional-entropy estimate but misses space-inclusive uncertainty and token reuse, despite inheriting token lengths. This is a hypothesis-generating observation, not proof of morphology or semantics.

## Next question

Do token-boundary position and short character history improve out-of-folio character prediction within the development data, and can the resulting constructions also reproduce token reuse without copying the empirical lexicon wholesale?

## Proposed comparison to finalize before execution

Use only the current training folios. Partition them into deterministic development folds by physical folio group; keep recto/verso and all witnesses together. Do not read the main validation/test text. Native witness/spacing views remain separate; report source and eligibility support. Fit all distributions, backoff parameters and any vocabulary on each fold's fitting subset only. Conditioning generation on observed token lengths is explicitly a conditional task, not a complete generative text model.

Compare a small fixed model family: unigram, homogeneous first-order Markov, second-order Markov, and first-order Markov conditioned on a few declared distances from token end. Include a position-only model to separate history from boundary information. Freeze a shared alphabet/unknown-symbol policy, normalized smoothing/backoff, context thresholds and complexity accounting before observing scores. Higher-order models need probability normalization and unseen-context tests; do not tune an unrestricted feature grid against the same folds.

Primary predictive endpoint: character negative log likelihood in bits, reported both character-weighted and folio-weighted. Any positional improvement must be compared against increased parameter count and a simpler baseline. Aggregate per-folio paired differences, with ranges and fold support. No claims of meaning from predictability.

For frozen constructions, additionally measure whole-token diversity, collision probability and local character uncertainty at the E004b sample budgets. Use multiple fixed generation seeds, and keep fitted/constructed quantities distinct from scored predictions. An empirical-token sampler should be a deliberately limited lexical-memorization control: it can trivially match marginal word frequencies without predicting order or unseen forms.

## Questions to resolve before freezing

- Which finite positional bins and smoothing rule give a transparent, limited comparison? Avoid choosing bins because they make Voynich unusually predictable after seeing the outcomes.
- Are there enough folio groups and nonempty contexts in every witness/policy fold? Print support first; do not quietly drop awkward folds.
- How much apparent improvement comes from template conditioning and forced stopping? Compare a model with explicit termination or normalize a fixed-length bridge if needed; label each likelihood's conditioning variables precisely.
- How will generator-token novelty and lexicon reuse be scored without leaking evaluation tokens into the seed lexicon? Count only fitting-fold vocabulary for novelty.
- Should context transitions include an explicit boundary symbol? Keep original token boundaries and no inter-locus transitions; document whether the target is within-token prediction, termination, or next-token production.

## Completion gate

A reproducible folio-separated development comparison with fixed models, full out-of-fold predictions/coverage, proper probabilities and joint generation diagnostics. This can identify a limited implementation worth evaluating later, not a language or cipher family. A genuinely predictive main-validation experiment and a publication novelty audit are later decisions. Parallel historical glyph/boundary and independent paleographic work remains necessary.

Local CPU target: minutes. No GPU or cloud requirement expected. Notify before any longer job.
