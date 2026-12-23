_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E178: Source-free folio association under known confounding

## Frozen question and invented data

Can writer-like token preferences produce page-category association without an independently added category effect? When does insufficient overlap make attribution unidentified? This is a software/method illustration using invented opaque token IDs, not a Voynich result, a test of the unread topic papers, or a new confounding theorem. [Protocol](../experiments/E178_source_free_confound_protocol_v1.md), [registration](../data/metadata/E178_preregistration.json), exposure.

All160cohorts contain48generated folios of200tokens from64opaque IDs:1,536,000tokens total. Four fixed hand/category overlap matrices and strengths0/0.25 are repeated across20seeds each. Hand distributions prefer opposite vocabulary halves; category distributions prefer even/odd IDs. Tokens have no accepted phonetics, language or embedded readable message. No actual manuscript data is parsed.

Marginal information aggregates category/token counts; conditional information measures the same association separately within each hand. Each p-value retains199whole-folio permutations: unrestricted category shuffles for marginal association, within-hand shuffles for conditional association. This tests different exchangeability references. Inference never treats200tokens as200independent folios. Threshold0.05 describes these fixed generated cases; it is not a semantic confidence score or a broadly calibrated error guarantee.

## Complete fixed result

| Overlap | Added category strength | Marginal detections /20 | Conditional detections /20 | Ready hand contrasts /2 | Both hands ready | Min conditional p | Max conditional p |
|---|---|---|---|---|---|---|---|
| crossed | 0.0 | 0 | 0 | 2 | True | 0.070 | 0.995 |
| crossed | 0.25 | 19 | 20 | 2 | True | 0.005 | 0.005 |
| exact_confounded | 0.0 | 20 | 0 | 0 | False | 1.000 | 1.000 |
| exact_confounded | 0.25 | 20 | 0 | 0 | False | 1.000 | 1.000 |
| near_confounded | 0.0 | 20 | 0 | 0 | False | 0.090 | 0.950 |
| near_confounded | 0.25 | 20 | 20 | 0 | False | 0.005 | 0.015 |
| partial | 0.0 | 20 | 3 | 1 | False | 0.015 | 0.770 |
| partial | 0.25 | 20 | 20 | 1 | False | 0.005 | 0.005 |

A ready hand contrast requires both categories to contain at least five distinct generated folios across three folds. The synthetic two-covariate gate is narrower than [E007's preserved H/L/I gate](E007_METADATA_SUPPORT_REPORT.md), which still has no eligible native matched comparison under its original rule. Partial/near/exact overlap failures cannot be promoted to native readiness.

In every exact-confounded cohort, category is fixed by hand. Conditional information is0 and conditional p is1, including all20cohorts with an actually added category mechanism. Those calculations cannot separate two perfectly confounded causes. This is unidentified attribution, not evidence that the generator lacks a category effect.

## Registered illustrative predictions

- Exact-confounded conditional information0/p1 in all40cohorts: **PASS**.
- Hand-only exact-confounded marginal detection>=18/20: **PASS**.
- Crossed added-effect conditional detection>=18/20: **PASS**.
- Crossed hand-only conditional detections<=5/20: **PASS**.
- Frozen support pattern crossed2/partial1/near0/exact0: **PASS**.

These predictions concern deliberately fixed generators. A hand-only marginal association is real association induced by the construction; calling it a statistical false positive would confuse association with causal attribution. Conditional success in the crossed generator does not validate all topic methods, all real confounders or recovered meaning. No family-wide null rejection or semantic model is claimed.

## Independent verification

All9scientific fixtures pass. Every1,536,000generated token,160cohort/covariate/probability arrays, 63680 permutation statistics,320p-values and320hand support contrasts are independently reconstructed. An entropy-based scalar formula agrees with the implementation's joint-probability formula to maximum 1.44415729e-15. All8aggregate rows and 12151 earlier sealed paths plus13LR003source paths retain their hashes. [Validation](../results/E178/v1/validation.json), [summary](../results/E178/v1/summary.json), complete cohort records, [aggregate records](../results/E178/v1/aggregates.json).


## Next step

Qualify the separate [sequential cache proposal](../experiments/E179_design_brief.md) on generated strings before any native TRAIN prequential evaluation. Its exchangeability mathematics must distinguish vocabulary persistence from actual order dependence. No closed corpus is opened by this report and no original metadata gate is relaxed.

## Plain-language explanation

We made up pages whose token patterns depend on a pretend writer, with or without a separate page-category effect. We know the causes because we programmed them. Then we checked whether grouping pages could separate those causes.

When writer and category always go together, the data cannot tell which caused a difference. The calculation reports no extra category information even when we deliberately included a category effect. When both writers appear in both categories often enough, the chosen method can detect the added effect in this simple example.

This explains why page clusters are useful clues but cannot by themselves tell us that Voynich words have meanings. The test did not use any Voynich text or improve a reader. Next we will check whether a model remembering earlier tokens measures page vocabulary, word order, or both, before a separately registered training-only manuscript test.
