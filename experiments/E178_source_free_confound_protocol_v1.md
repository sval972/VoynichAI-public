# E178: Source-free page-category confounding and permutation qualification

## Question and bounds

Before applying topic/association methods to Voynich training material, can a restricted statistic distinguish a known hand-like distribution effect from a separately added page-category effect when overlap exists? Can it report the absence of overlap without treating a p-value of1 as evidence of no category effect? This is an established confounding/permutation illustration, not a new semantic discovery or a benchmark of unread topic-model papers. No native, CAL, manuscript images/text/features, language corpora or external acquisition enters this experiment. LR003's abstract screen is context; E007's original native support failure stays unchanged.

## Frozen generated data

Two hand-like classes H0/H1 and two category classes S0/S1;64 opaque token IDs with no phonetic or semantic mapping. Four overlap matrices, all48 independent generated folio units: crossed[[12,12],[12,12]], exact-confounded[[24,0],[0,24]], near-confounded[[23,1],[1,23]], partial[[16,16],[0,16]]. Row=hand,column=category. Folios ordered by hand then category; fold=i%3, explicit unique group IDs. Each folio has exactly200 independent generated tokens.

Hand0 token distribution places90% uniformly onIDs0..31 and10% on32..63; hand1 reverses these. Category0 places90% uniformly on even IDs and10% onodd; category1 reverses these. Mixture p=(1-strength)*p_hand+strength*p_category with strength0 or0.25. For each matrix/strength use20seeds:178001+10000*matrix_index+1000*strength_index+replicate. Generated IDs embed no readable message. Preserve every token, group/covariate and probability vector.160cohorts/7680folio units/1,536,000tokens; no simulated folio is an actual manuscript page.

## Fixed statistics and null operations

Marginal empirical mutual information between category and token ID, in bits, uses aggregated folio histograms. Conditional information is the token-mass-weighted average of the same association within each hand. No smoothing, dimensionality reduction or learned vocabulary. Compute exact observed counts/probability terms; no token-level independence assumption in inference.

For each cohort draw199whole-folio permutations of category labels globally, and199within each hand, preserving that stratum's category margins. Permutation RNG=1789000+cohort_index; draw global then conditional for each iteration. P=(1+number of permuted statistics >= observed-1e-12)/200; retain every statistic/count/p-value, no outcome-selected seed or threshold. Detection threshold0.05 is a benchmark description, not a semantic confidence score. Report fixed20seed detection counts; these repeat one deliberately chosen generator family, not a population of languages or manuscripts.

A hand-specific support contrast qualifies only when both categories have>=5distinct generated folio groups across>=3folds. Report each hand and whether both qualify, preserving exact/near/partial failures. This synthetic H/S gate is narrower than E007's H/L/I gate and cannot override it. Unsupported cells may be calculated as software controls but are not inferentially ready native comparisons. In exact-confounded data, all conditional statistics are0 and all conditional p-values1 even with strength0.25; this means attribution is unidentified, not that category mechanisms are absent.

## Registered predictions

1. Mathematical correctness: independently reconstructed generator counts, every observed/permuted statistic, integer tail count/p-value and support ledger agree; scientific fixtures pass.
2. Exact-confounded conditional statistic0/p1 in all40cohorts; both hand support gates fail.
3. Hand-only exact-confounded marginal detection>=18/20; this is real marginal association induced by confounding, not a statistical false-positive claim.
4. Crossed strength0.25 conditional detection>=18/20; crossed hand-only conditional detections<=5/20. These are finite generated-design sensitivity predictions, not universal guarantees.
5. Both hand contrasts qualify only in crossed data; partial qualifies one, near/exact qualify zero. Preserve all failures; no relaxation after outcomes.

Primary readiness is correctness, with each illustrative prediction separately PASS/FAIL. A combined label never turns synthetic association into meaning or permits a native causal comparison. Every method/model/source assumption stays explicit.

## Verification and operations

Register protocol/generator/module/tests/driver/verifier/inputs before generation. Independently regenerate every token/cohort/covariate/probability, scalar contingency sums and entropy formulation (distinct from joint-ratio implementation), all63,680permutation statistics, everyp/support/aggregate count, no mutation, repeated labels/degenerate strata/bounds, prior sealed hashes. Save each completed cohort before the next; fixed seeds and immutable output dirs. Expected local CPU3–10minutes/under10MB,20secondstorage guard. No GPU/Azure/publication/contact; plain-language report required. A future native TRAIN-only contract must be registered separately and honor the existing support/exposure gates.
