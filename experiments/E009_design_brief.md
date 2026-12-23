# E009 design brief: compare unit models on the same observable text

Created after E008, 2026-09-19. **Draft, not frozen or executed.**

## Plain-language explanation

Counting larger units changes some manuscript patterns, but an easier prediction score per larger unit would not be a fair comparison. The next experiment should make both models predict exactly the same typed word. A unit model must add up every possible sequence of its units that produces that word, and its probabilities must add up to one across all words of the supplied length.

## Bounded next step

Design and prove a finite dynamic program for a model over variable-width detailed STA units, decoded back to the source's EVA spelling. Condition only on the same supplied EVA token length as E006; do not give the new model the observed STA unit count. Sum probabilities of all unit sequences that decode to a word, including noncanonical sequences. Normalize by the probability of reaching the required decoded length without overshooting it. Check the sum over all strings in small synthetic alphabets and compare numerator/normalizer/generation against exhaustive enumeration.

Freeze no more than two unit configurations before outcomes: smoothed independent units, and previous-unit plus the existing finite position bins measured in decoded EVA offsets. Keep source-specific mappings, main-train development folds, unchanged E003 eligibility and the E006 M2P character baseline. Fit only on canonical unit encodings of fitting folios; explicitly disclose that this is a fixed fitting rule rather than a maximum-likelihood optimization of the summed surface likelihood. No new mixture-weight, segmentation or smoothing search.

A frozen numerical protocol must specify shared-denominator losses, all preimage/length normalization checks, capacity reports, fixed generation seeds and decoded-token reuse/novelty diagnostics. The target is conditional structural prediction, not segmentation, stopping or translation. A result can favor one tested parameterization without establishing a historical alphabet or production mechanism. Preserve failed outcomes and all prior unit/metadata limits.
