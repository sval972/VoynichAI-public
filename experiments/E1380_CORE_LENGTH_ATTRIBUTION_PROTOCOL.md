# E1380 — Split the stripped-core score into length and spelling

Cycle 61 block 5. Freeze before TRAIN and numeric archive passes.

## Decision

E1379's stripped-core law has negative point estimates on unfamiliar cores, with uncertain intervals. Ask whether the discrepancy is primarily in core length or in glyph sequences at a given length. The rival mechanisms make different predictions for those two components. E1359 attributed complete-line extent rather than word-core scores. Park changing the edge law, replacing the corpus and tuning another canonicalization.

## Frozen comparison

Use the exact E1379 population, fits, eligibility, q/y attachments, role and prior-y flag. Reconstruct only the already fixed model fits. Under both the raw induced core law and the stripped-core law, obtain the mass at each possible core length from the finite-state coefficients, dividing by the same E1379 normalizer. For raw words the optional q and y do not count toward core length. All lengths are charged. Verify the archived total mass within 1e-10 with an omitted tail at most 1e-12. Record each observed length and its probability under both laws.

The log score for a full eligible word equals the core-length log score plus the core-sequence log score at that length plus the shared edge log score. Subtract the exact length gain from the original total gain to get the sequence gain. Preserve the original excluded words at zero gain. Use E1379's gate, ALL and NOVEL strata, equal group weight and 2,000 paired group draws, seeds 1380000/1. Primary is NOVEL. LENGTH_LOSS_DOMINATES requires both length means below −.02 and both upper endpoints below zero, and length-minus-sequence upper endpoints below zero in both views. Mirror for SEQUENCE_LOSS_DOMINATES. Otherwise UNRESOLVED. Report all contributions. This is an attribution within fixed models and does not change the original verdict.

## Access and verification

One pass per phase on each exact E1165 TRAIN frame and the matching E1379 numeric result. Check all line and token identities, roles, novelty, normalizers and fixed score accounting. Producer computes length coefficients by forward reach; auditor computes them by backward terminal propagation. Verify against a geometric exact-support fixture, and ensure each observed coefficient is positive. Check both independent group resampling implementations. Cap each phase at 150 seconds and output at 16 MiB combined. No new fitted specifications, generation, old verifier replay, raw/protected text, external retrieval, image or page reading. Preserve failures and retire unused passes.
