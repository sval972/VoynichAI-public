# E092 design brief — Selection-aware order references and vacuous-score certificates

Keep E091 inputs fixed. Audit two issues before any native application.

First, selecting among PREFIX/BALANCED/BIBLE by the highest observed contextual score must be repeated for every matched reference. Compare exact maxima of P_C/P_U across the three models (same query length) with naive ranks that freeze the actual-order winner. Preserve ties and prove adjusted rank cannot look stronger than the naive winner's rank for the same100 orders. This is correction only for this fixed three-model family, not arbitrary languages, keys, preprocessing or past adaptivity.

Second, derive and verify all-UNK scores for the same segment lengths under each model. Every permutation must tie. Compare absolute scores with natural controls only to demonstrate why raw score magnitude is not sufficient evidence; no acceptance threshold. Preserve the analytical expression and explicit synthetic decoder checks.

Register before calculation. Reuse sealed exact path probabilities and source-group membership; no new fitting, query text, native data or semantic translations. The next research decision should address stronger structured false controls and the conditions under which order-blind search can be held fixed during an order test.
