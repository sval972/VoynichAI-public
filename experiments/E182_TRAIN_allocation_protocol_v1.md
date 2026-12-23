_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E182 — Fixed native TRAIN page-allocation contrast

## Question and frozen scope

E180 has small fixed alpha20 page-cache gains under equal physical-leaf weighting, but pooled gains and global lexical comparisons largely fail. E181 exact generated controls qualify donor allocation and demonstrate leaf mixtures versus within-leaf page concentration. LR004 reviews overlapping distribution/shuffle prior art; no novelty or semantic claim. This study asks whether the original word-to-page allocation has lower complete count-cache loss than fixed conditional redistributions.

Read only the six sealed E180 token_predictions.jsonl.gz archives and their results/fingerprints, development fold/physical split metadata and qualified E179/E181 code. Validate every literal length, TRAIN group, page and fold against frozen metadata. All six views remain, with four distinct fingerprints; identical IT views use the same random streams and do not provide independent replications. Do not parse global native corpus, CAL/FINAL/native validation/test/UNSELECTED/author-test files. No fitting, new data, tokenization, witness merge, cache-strength or scale search.

## Allocation and endpoints

Keep destination page, physical group, fold and supplied token-length slots. Use alpha20 unchanged and each word's unchanged archived fold-specific M2P base bits. Preserve all words once in each allocation. Two fixed donor scopes: physical_group × literal length (primary) and development_fold × length (broader secondary). Uniformly shuffle donor occurrence indices independently in each stratum in deterministic insertion order. Seed each scope by the first16 SHA256 bytes of E182-allocation-v1|view_fingerprint|scope interpreted as a big-endian integer with Python random.Random. Exactly199 independently generated allocations per scope/view, retain every complete donor-index vector and complete page/leaf scores. Identical words are not artificially deduplicated; occurrence permutations induce their correct multiset allocation weights.

Primary statistic is the complete sequence cache total NLL in bits (equivalent ranking to pooled-character loss since supplied lengths stay fixed). Lower is stronger concentration under this cache. This avoids changes in equal-leaf baseline weighting during broad redistributions. E180 equal-leaf weighting remains unchanged as a historical and secondary description, not a replacement endpoint. Preserve all observed page/leaf scores and compare to E180 within1e-10. Whole M2P baseline NLL must be invariant under every permutation; per-leaf baseline is invariant only within-leaf, not the broader fold scope. No null refitting.

For each scope/view conditional Monte Carlo tail = (1+number of null total losses <= observed total loss+1e-12)/200. Registered primary prediction: all six within-leaf tails<=.05. Registered secondary prediction: all six broad-fold tails<=.05. Both can fail; preserve each tail, effect size, full null losses and immobile denominators. Minimum resolution .005, no universal/familywise significance or mechanism inference. Any additional subgroup/alternative statistic is exploratory and must not rescue these endpoints.

A stratum offers an allocation contrast only when it spans at least two pages and two literal word types. Report every scope's total/movable strata, slots, pages, leaves and single-page leaf count; retain immobile strata in all scores. No within-leaf signal cannot exclude leaf-level effects, and even a strong signal cannot identify meaning, language, writer, direction or historical copying.

## Correctness, execution and preservation

Before registration run E17913/E18111/archive11/integration8 scientific fixtures (43). Freeze driver/verifier/helpers/protocol/input hashes and commit before outcomes. Independent verifier reconstructs all TRAIN rows, seeded donor vectors, stratum constraints and complete scores using separately accumulated rising-factor terms, then checks observed E180 values, all2,388allocations, tails, predictions, movable denominators and fixed-base invariance. Absolute loss/score tolerance1e-10; report all maxima. Original protocols and sealed files remain immutable.

