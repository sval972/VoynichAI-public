# E184 — Analytical allocation means pass source-free exhaustive checks

2026-10-03. Qualification uses invented words only. Standard marginal expectations are not algorithm novelty and do not identify a Voynich mechanism.

## Question, fixed method and results

Can we calculate the average page count-cache loss over every allowed redistribution without drawing more manuscript shuffles? The page/length denominator remains fixed. Each word's count on a destination page has a hypergeometric marginal determined by the permitted stratum population, word count and page slots. We average the rising-factor negative log contribution against exact rational marginal weights, then sum these expectations. Linearity needs no independence between words; it does not provide a variance or tail probability.

The original five E181generated cases and all5,062unique allocations are preserved. Four additional fixed cases cover unequal page sizes, two development folds with swapped skewed bases, an extremely rare base probability, and a three-word-type vocabulary. Another450allocations give5,512total and18case/scope comparisons. No manuscript word or new source enters.

| Generated case | Scope | Allocations | Analytical mean total bits | Maximum mean difference |
|---|---|---:|---:|---:|
| leaf_only | physical_group | 1 | 11.2294196882 | 0.000000000000e+00 |
| leaf_only | development_fold | 924 | 12.0902595619 | 5.329070518201e-15 |
| page_local | physical_group | 400 | 12.1763435492 | 2.220446049250e-16 |
| page_local | development_fold | 924 | 12.0902595619 | 5.329070518201e-15 |
| balanced | physical_group | 400 | 12.1763435492 | 2.220446049250e-16 |
| balanced | development_fold | 924 | 12.0902595619 | 5.329070518201e-15 |
| mixed_lengths | physical_group | 144 | 12.0982192799 | 3.552713678801e-15 |
| mixed_lengths | development_fold | 420 | 12.0458369851 | 0.000000000000e+00 |
| single_page_groups | physical_group | 1 | 11.2294196882 | 0.000000000000e+00 |
| single_page_groups | development_fold | 924 | 12.0902595619 | 5.329070518201e-15 |
| unequal_pages | physical_group | 56 | 8.0544730435 | 3.552713678801e-15 |
| unequal_pages | development_fold | 56 | 8.0544730435 | 3.552713678801e-15 |
| two_folds | physical_group | 36 | 9.7042781019 | 1.776356839400e-15 |
| two_folds | development_fold | 36 | 9.7042781019 | 1.776356839400e-15 |
| rare_base | physical_group | 16 | 27008.4659818827 | 3.637978807092e-12 |
| rare_base | development_fold | 70 | 28293.5824926583 | 0.000000000000e+00 |
| trinary | physical_group | 90 | 9.6836000742 | 2.220446049250e-16 |
| trinary | development_fold | 90 | 9.6836000742 | 2.220446049250e-16 |

All18registered mean comparisons pass the unchanged1e-10tolerance. The maximum discrepancy is3.637978807091713e-12. Rare probabilities remain finite through stable log terms; immobile arrangements retain their exact expected score. These checks qualify this finite grid, not every possible larger input or a probability model fitted to meanings.

## Independent verification and scope

34scientific fixtures pass. The verifier does not import the production expectation/scoring implementation. It independently reconstructs all5,512allocations/scores and means, then enumerates success-position subsets for17distinct hypergeometric distributions, verifying144marginal contributions. Every marginal rational mass is1 and its mean count equals nK/N. All13,821priorsealed file checks pass. Complete generated data, allocation ledgers, contributions, failures/drafts and fixed means remain. Guards report no new storage events.

The calculation concerns an average. Correlations between word counts matter for the distribution around that average; summing marginal variances as if counts were independent is not authorized. This cannot replace E182's registered199draws or turn its.005resolution floor into an exact tail. It is not a new native confirmation and does not change the existing cache strength, witnesses, score weights, E180failures or held-out exposure.

## Plain-language explanation

**Question.** Instead of repeatedly rearranging words, can we calculate the average score across all possible permitted rearrangements?

**Approach.** We used invented texts short enough to rearrange exhaustively. We compared that exhaustive average with a formula that considers how often each word would land on each page.

**Findings.** The formula matched all18comparisons closely, including uneven page sizes, several word types and very rare words. It provides a checked way to calculate the average in these controls.

**Limits.** An average does not tell us how surprising one particular score is. This calculation has not read or translated any manuscript text, and larger manuscript-scale use still needs its own registered checks.

**Next step.** Separately register a TRAIN-only application to the frozen E182archives, with independent rational-weight reconstruction. Keep its interpretation as an effect-size calculation, preserve the earlier shuffle results, and avoid extra tuning or reserved-text exposure.

[Protocol](../experiments/E184_source_free_expectation_protocol_v1.md), [validation](../results/E184/v1/validation.json), complete means and marginal terms, [prior-art scope](LR004_WORD_DISTRIBUTION_REVIEW.md).
