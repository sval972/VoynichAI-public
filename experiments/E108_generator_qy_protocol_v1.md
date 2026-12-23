# E108 fixed generator trajectories under the E107 diagnostic, v1

2026-09-30. Register before new generator prediction fits. No generator execution, parameter tuning, new seeds or new native text.

## Sources and honest experimental unit

BASE: E026 primary seeds19 and55 generated_only.txt. NO_SPECIAL: E068 NO_SPECIAL_19 and55 generated_only.txt. Each text has1,199 generated lines. The displayed initialization line is excluded, but influence of all11 internal initialization words remains. Rules and initialization were externally manuscript-informed; these are not independently learned controls from our training partition. E026 restricted-build adaptations and E068 whole-trajectory divergence remain limitations.

A complete trajectory is one document. Fit on seed19 and evaluate on55, then reverse. Do not invent independent pages, folds or line clusters. Both seeds share initialization and configuration. BASE versus NO_SPECIAL observations after divergence are not aligned counterfactual word pairs. Only two fixed seeds cannot estimate a generator-population distribution.

Reconstruct disjoint four-word windows within each line, excluding incomplete tails, and require equality with sealed E027 BASE/E068 altered pools. Use EVA and fixed STA_IT,STA_ZL conversions, roundtrip all forms. No text merge or normalization.

## Fixed draws and predictors

For each variant BASE,NO_SPECIAL, each direction19->55,55->19, and each repetition0..15: select512 distinct fitting windows from the fitting trajectory and64 distinct evaluation windows from the other trajectory. Use Python random.Random(seed).sample(range(pool_N),budget), sorted. Seed = int.from_bytes(SHA256('E108-v1|VARIANT|FITSEED|EVALSEED|REP|ROLE').digest()[:16],'big'), ROLE is fit or evaluation. Share exact selections across representations. Log seeds and indices. No resampling after a result.

Use E107 lag_examples and NeighborPredictor unchanged: two targets/window(indices2,3), adjacent context lengths capped3, initial vocabulary+UNK fitted only on the1,024 selected training outcomes, alpha1/2 and backoff20. CTX/A/R/AR all predict the same128 evaluation targets. Literal y/q or their exact STA spellings. No new predictor, pair, feature or smoothing parameter. All-target primary, known-target secondary with occurrence weighting. Retain complete model counts, probabilities, full distributions checked, q-absent/unseen-cell support, individual draw and direction means.

## Predictions and comparisons

Based on E027/E068 weak boundary dependence, predict every sealed E107 native mean CTX-minus-A gain will exceed its compatible generator variant/direction mean. Four native configurations x2 variants x2 directions =16 descriptive contrasts; use EVA for both native EVA views and witness-specific STA for STA views. Also retain corresponding differences for all six E107 contrasts, including R-minus-A and A-minus-AR. No statistical threshold, pairwise fold matching or claim of independent80/16 samples. Native groups and synthetic trajectory sampling differ despite equal window counts.

Do not predict a monotonic BASE->NO_SPECIAL effect on q/y gain: the removed branch concerns a narrower internal dy predicate and E068 surface/raw/reference effects disagree. Report four direction/unit/variant averages and any contrary sign without extending seeds. The primary comparison concerns these artifacts and fixed predictors; no rejection of all copying mechanisms or evidence of semantics.

## Verification/resources

Test deterministic role/direction selection, valid budgets and same selections across representations plus all33 E107/model correctness tests. Independently reconstruct source pools, encodings, selections, tables, rational probabilities, every score/contrast and source-document separation. Prior hashes remain immutable. Short CPU job under five minutes, <35MB outputs. No Java run, GPU, Azure or download. Plain-language report and local commit. Next a bounded literature/novelty synthesis before writing a manuscript, not further native predictor tuning.
