# E1359 — What drove the word-budget score gain?

Cycle 57 block 4. Frozen before any numerical inputs for this analysis.

## Bounded decision

1. Decompose E1128's joint advantage using E1358's exact conditional score. This separates two explanations for an established result on the same manuscript lines and is selected.
2. Draw another finite set of generated lines to compare word counts at matched lengths. E1357 lacked common support and E1358 has since computed the exact conditional law, so this is parked.
3. Try another duration parameter for the same base process. This adds flexibility before we know what the existing gain measures and is parked.

## Predictions and analysis

The glyph and word budgets reweight the same eligible base law, by N and K respectively, where N is nonspace glyph count and K is number of words (K >= 3). Conditional on both N and K they assign the same probability to each spelling and boundary arrangement. At fixed N, GLYPH has the CONTINUOUS conditional K law. By the chain rule the full WORD minus GLYPH score equals the marginal N score plus the conditional K score. A length-driven gain predicts that the marginal N score exceeds the conditional score. A count-driven gain predicts the reverse. This is attribution within the fitted alternatives.

Primary summary is the equal-group mean, separately in ZL and IT, using 2,000 paired group bootstrap draws with the existing E1358 implementations and seeds 1359000 and 1359001. Report joint, conditional, marginal and marginal minus conditional scores and pooled means in bits per line. Classify EXTENT_DOMINANT if both marginal means exceed .05 and both marginal and marginal-minus-conditional intervals lie above zero. Classify CONDITIONAL_DOMINANT on the mirror rule for the conditional and conditional-minus-marginal scores. Otherwise UNRESOLVED. This tests dominance, not equivalence or a physical margin mechanism.

## Bound inputs and verification

Use only the two E1128 group summary files, ten corresponding E1128 fold fit packets projected to evaluation identities, and one E1358 result per phase (its producer for production, independent auditor for audit). Bind all 14 files to previously frozen digests. E1128 and E1358 derive from the same earlier held-out-by-group TRAIN folds. Match exact evaluation index sets, fold/group lists, and per-group line and glyph totals. The auditor derives the joint gain from the model losses rather than the archived gain and recalculates conditional log ratios from the independent curves. Also check archive and reconstructed group gains, E1128 grand means, and line counts. No fitting, generation, retrieval, page reading, raw text, protected data, or prior verifier replay.

At most one verified read per phase per permitted file. Each phase is capped at 60 seconds, 16 MiB decompressed per input and 2 MiB output, with exact pass journal and exclusive start, result and receipt. Keep partials, stop on error, no replay. Audit compares group and summary scores, not a new independent manuscript sample.
