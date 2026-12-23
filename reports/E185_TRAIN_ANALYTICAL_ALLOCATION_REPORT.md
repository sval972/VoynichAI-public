_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E185 — Fixed TRAIN analytical allocation means

2026-10-03. Adaptive effect-size accounting; no independent confirmation or translation.

## Question and method

E182 found word concentration on pages under two named redistribution controls. E185 asks how far the observed complete count-cache score falls below the exact null average. It uses the six frozen E180 TRAIN archives and preserves every E182 draw, tail, literal token, page, physical leaf, development fold, baseline and alpha20. The first scope reallocates words within physical leaf and length; the second within development fold and length. Page slots and word populations are fixed. Exact rational hypergeometric marginal weights give the expected contribution of each word to each page; summing expectations requires no independence between counts.

## Results

Positive mean-minus-observed values show lower observed cache loss than the null average. Bits measure this particular predictive score; they are not translated information or a measure of decipherment progress.

| View | Scope | Observed bits | Analytical mean bits | Mean minus observed bits | Difference per character | Analytical minus 199-draw mean bits | Original tail |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL_strict-v1 | physical_group | 50388.112916962 | 50692.517987581 | 304.405070619 | 0.010258655 | 4.609185219 | 0.005000000 |
| ZL_strict-v1 | development_fold | 50388.112916962 | 51687.630789363 | 1299.517872401 | 0.043794624 | 9.218453082 | 0.005000000 |
| ZL_uncertain-split-v1 | physical_group | 94890.488215867 | 95381.445118567 | 490.956902699 | 0.008881757 | 4.203279981 | 0.005000000 |
| ZL_uncertain-split-v1 | development_fold | 94890.488215867 | 97872.068758827 | 2981.580542960 | 0.053938899 | -2.479377943 | 0.005000000 |
| ZL_uncertain-join-v1 | physical_group | 96078.530920849 | 96564.840460137 | 486.309539288 | 0.008810115 | -8.436120702 | 0.005000000 |
| ZL_uncertain-join-v1 | development_fold | 96078.530920849 | 98786.568339312 | 2708.037418464 | 0.049059538 | 3.350611202 | 0.005000000 |
| IT_strict-v1 | physical_group | 127371.009873230 | 128068.795985750 | 697.786112520 | 0.009620390 | 4.114230909 | 0.005000000 |
| IT_strict-v1 | development_fold | 127371.009873230 | 131814.925768303 | 4443.915895073 | 0.061268349 | -17.263705488 | 0.005000000 |
| IT_uncertain-split-v1 | physical_group | 127371.009873230 | 128068.795985750 | 697.786112520 | 0.009620390 | 4.114230909 | 0.005000000 |
| IT_uncertain-split-v1 | development_fold | 127371.009873230 | 131814.925768303 | 4443.915895073 | 0.061268349 | -17.263705488 | 0.005000000 |
| IT_uncertain-join-v1 | physical_group | 127371.009873230 | 128068.795985750 | 697.786112520 | 0.009620390 | 4.114230909 | 0.005000000 |
| IT_uncertain-join-v1 | development_fold | 127371.009873230 | 131814.925768303 | 4443.915895073 | 0.061268349 | -17.263705488 | 0.005000000 |

The adaptive registered sign prediction holds in all six views under both scopes. Six views contain four distinct fingerprints. Three IT representations have bit-identical ordered canonical slots and reuse one deterministic calculation; their separate records are preserved, and they are not independent replications. The within-leaf result is more specific than a difference between leaves alone, but it does not distinguish subject matter, writing procedure, page layout or transcription effects. These averages do not rescue E180's failed global-LEX comparisons or weak pooled gains.

## Verification and limits


This is an adaptive follow-up to E182, not a fresh significance test. A marginal mean gives no exact tail, variance or quantile. All original E182 conditional tails remain .005, the resolution floor of its unchanged199 draws. No new shuffles, strength tuning, language selection, global corpus parsing or validation/test/CAL/FINAL exposure occurred. Finite-precision logarithms remain numerical approximations although marginal weights are exact rational numbers. Structural fit does not identify language, cipher or meaning.

## Plain-language explanation

**Question.** Are the words on a page arranged in a way that makes that page easier to predict than an ordinary allowed rearrangement?

**Approach.** We used the existing training texts and calculated the average score over all permitted rearrangements, rather than creating more random rearrangements. We kept the earlier rules and independently checked the arithmetic.

**Findings.** Every tested text version has a better observed score than the calculated rearrangement average. Words cluster by page even when the comparison stays within a physical leaf. This sharpens the size of a pattern already found in E182.

**Limits.** Clustering does not tell us what a word means. A recipe, a writing habit, a copying process or a layout rule can all create clusters. This follow-up does not supply a stronger probability claim or a decipherment.

**Next step.** Use controls that distinguish plausible mechanisms, with explicit predictions. In parallel, test the image reader on invented symbols with known answers to learn whether its optimization can work before relying on historical labels or manuscript pictures.

[Protocol](../experiments/E185_TRAIN_expectation_protocol_v1.md), [independent validation](../results/E185/v1/validation.json), [complete results](../results/E185/v1/summary.json), [E182 report](E182_TRAIN_PAGE_ALLOCATION_REPORT.md), [prior-art review](LR004_WORD_DISTRIBUTION_REVIEW.md).
