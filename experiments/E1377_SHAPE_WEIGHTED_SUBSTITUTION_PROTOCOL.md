# E1377 — Does word shape make a shared substitution family predictive?

Cycle 61 block 2. Freeze before the TRAIN and numeric passes.

## Decision

E1376's uniform replacement family lost to independent redraw on literal unfamiliar words in IT and was unresolved in ZL. Test one explicit difference: alternatives with higher off-fold background spelling probability should be selected more often than equally weighted alternatives. E1284 used a background over substitutions to locate an observed change, and E1159 used actual preceding donors. Neither tests whether this weighting improves latent line-family persistence on literal unfamiliar targets at matched marginals. Park other replacement strengths, edit types and new source acquisition.

## Frozen laws and prediction

Retain E1376's off-fold anchors, fixed alphabet, half probability of retaining the anchor, uniform choice of the edited position, and unchanged tail count, background B and mixture weight. For a chosen position, weight each distinct replacement by B of the resulting complete word. Normalize over every alternate glyph at that position, including fitting-unseen spellings. No observed target vocabulary contributes to normalization. This changes glyph choice only, leaving the position law unchanged.

Compare WEIGHTED_SHARED with WEIGHTED_REDRAW using the same weighted family marginal. Use the frozen E1376 uniform shared-versus-redraw gain as a comparator and verify exact line, token, novelty and fold alignment. Report the difference in persistence gains, weighted minus uniform redraw, and weighted minus uniform shared. The latter two can improve even if persistence fails. Literal words are scored from earlier tail words and the known slot count only. Classify NOVEL by absence from off-fold anchors after scoring.

Use E1376's novel support gate. Primary is NOVEL equal-group bits per literal word with 2,000 paired group draws per view and seeds 1377000/1. WEIGHTED_PERSISTENCE requires both weighted shared minus weighted redraw and the weighted-minus-uniform persistence interaction to exceed .01 bits with positive lower bounds in both views. Otherwise UNRESOLVED. Report ALL as a secondary stratum and retain every result. No generation or further weighting variants from this packet.

## Verification and scope

One pass per phase on each E1165 derived TRAIN frame and the corresponding E1376 numeric result. Validate previous group and identity ledgers. Producer computes exact affected factors in the stopped spelling law. Auditor independently evaluates full literal word probabilities for all alternatives. Verify normalization, same marginals and exact invented sequence calculations. Reuse the independent incremental scorers from E1376. Retain numeric token records and no saved word output. Cap each phase at 180 seconds and combined outputs at 16 MiB. Preserve partials and retire unused passes on error. No raw/protected data, old verifier replay, retrieval, page reading, images or external access.
