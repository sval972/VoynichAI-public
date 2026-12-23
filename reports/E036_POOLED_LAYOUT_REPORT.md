# E036 — A general line-ending preference transfers across word forms

2026-09-21. Completed bounded development comparison. Both registered primary criteria pass. No decipherment, sound, language, common-letter identity or publication novelty is established.

## Plain-language explanation

A simple shared rule works better than learning a separate line-ending rule for every preceding-letter sequence: among endings transcribed as r or m, m becomes much more likely at the end of a line. Sharing that preference lets the model make better predictions even when it has never seen that particular preceding-letter sequence in its fitting data.

The shared rule improves the earlier character model by about **0.006 bits per character** in both transcriptions, roughly **0.3% of its average prediction loss**. This is a measurable but small improvement across the full text. Separate preferences for individual preceding-letter sequences add another small gain after the shared rule. Thus both broad layout and more specific spelling patterns matter to these predictors.

The gains repeat across the five primary development folds, but some individual folios become worse. These are repeatedly used research data, not a fresh confirmation set. The result tells us how to predict spellings slightly better; it does not tell us whether the two signs share a sound, represent abbreviations, or have any connection to Hebrew.

Next we should test a different explanation: how much remains when comparing the same preceding letters on the same physical folio? The proposed next step uses fixed-count reference tables, not more tuning of this model family.

## Frozen comparison and interpretation

[Protocol](../experiments/E036_pooling_protocol_v1.md) and [registration](../data/metadata/E036_preregistration.json) precede all added model outcomes. Reuse E032's four training cohorts, two intervention masks and five physical-folio development folds. Old five models and their normalized baseline distributions remain unchanged. Each new choice model uses only the other four folds' eligible r/m counts. Native main validation/test material remains computationally untouched.

A surface base means the literal token without its final character; it does not assert a linguistic stem. POOL_LINE shares an interior-versus-last m probability across bases, smoothed toward the global m rate with fixed strength 20. POOL_MARKER uses marked paragraph-end versus unmarked/unknown. The two BASE refinements smooth each base-by-context cell toward its pooled context probability, also strength 20. Empty cells inherit their parent. No hyperparameter search occurred.

All models score the original strings, including unchanged non-r/m tokens, and preserve the baseline r+m probability mass. Lengths and layout are supplied; these are not unrestricted text generators. STA compatibility depends on both hypothetical endings, never the observed outcome. Unseen bases inherit the shared position preference; old E032 LINE backed off to the global choice for such bases. Consequently this comparison measures a different pooling strategy, not evidence that a newly discovered glyph feature was added.

## Primary effect sizes

Equal-physical-folio average bits/character; lower is better. Both panels score 43 physical folios and 679 loci. ZL has 5,647 tokens / 29,522 characters; IT 5,702 / 29,516. The witnesses cover overlapping manuscript material and are not independent replications.

| Model | ZL | IT |
|---|---:|---:|
| M2P | 1.849717066 | 1.852339220 |
| GLOBAL | 1.849188968 | 1.852522091 |
| BASE | 1.848896678 | 1.852182813 |
| LINE | 1.848049661 | 1.851151875 |
| MARKER | 1.848839357 | 1.852165681 |
| POOL_LINE | 1.843654095 | 1.846734191 |
| POOL_MARKER | 1.849327020 | 1.852684456 |
| POOL_LINE_BASE | 1.843378225 | 1.846483814 |
| POOL_MARKER_BASE | 1.849036533 | 1.852416536 |

Positive gain means first model loss minus second model loss. Every registered contrast is retained:

| Contrast | ZL gain | IT gain | Positive folds ZL / IT | Worse folios ZL / IT |
|---|---:|---:|---:|---:|
| M2P → POOL_LINE | 0.006062971 | 0.005605029 | 5/5 / 5/5 | 10 / 9 |
| BASE → POOL_LINE | 0.005242583 | 0.005448623 | 5/5 / 5/5 | 6 / 7 |
| LINE → POOL_LINE | 0.004395566 | 0.004417684 | 5/5 / 5/5 | 8 / 8 |
| POOL_MARKER → POOL_LINE | 0.005672924 | 0.005950266 | 5/5 / 5/5 | 6 / 6 |
| POOL_LINE → POOL_LINE_BASE | 0.000275871 | 0.000250377 | 5/5 / 5/5 | 13 / 13 |
| POOL_MARKER → POOL_MARKER_BASE | 0.000290487 | 0.000267921 | 4/5 / 4/5 | 9 / 10 |
| POOL_MARKER_BASE → POOL_LINE_BASE | 0.005658308 | 0.005932722 | 5/5 / 5/5 | 6 / 5 |

The pooled-transfer criterion passes in both witnesses: POOL_LINE beats M2P, BASE, old LINE and POOL_MARKER in average loss, with five positive folds for both required fold contrasts. The separate incremental-base criterion also passes in both primary witnesses with five positive folds. These are prespecified descriptive development gates, not significance tests.

The increment from individual bases is much smaller than the gain from pooling position. It remains useful to retain both explanations rather than claim either generic layout or word-specific spelling fully accounts for the pattern. The general paragraph-marker pool is weaker than line position and even worse than M2P in IT; absence of a paragraph marker is unknown, so this does not disprove true paragraph effects.

## Transfer, fitted rates and capacity

ZL: fitted pooled m probability among the r/m pair ranges from **5.4%–8.7% interior** and **53.6%–58.9% last** across fitting folds. Unseen bases contribute 52.466138 of 126.503231 total saved bits over old LINE (41.5%); these are signed descriptive contributions, not causal fractions. The added base refinement saves 4.745116 total bits beyond the pool. POOL_LINE uses three binary choice rows including the global parent; POOL_LINE_BASE uses 196–285 observed rows.

IT: fitted pooled m probability among the r/m pair ranges from **5.4%–8.7% interior** and **56.0%–61.3% last** across fitting folds. Unseen bases contribute 55.974095 of 133.107049 total saved bits over old LINE (42.1%); these are signed descriptive contributions, not causal fractions. The added base refinement saves 4.277835 total bits beyond the pool. POOL_LINE uses three binary choice rows including the global parent; POOL_LINE_BASE uses 198–289 observed rows.

These conditional pair probabilities are not the probability that any token ends in m. The existing baseline controls total r/m mass. Unseen-base POOL_LINE_BASE and POOL_LINE are mathematically identical; stored differences up to about 4e-15 bits are floating-point roundoff. All four capacity counts for every panel/fold are saved. They describe realized rows rather than a formal complexity penalty; all models share the much larger M2P baseline.

## Every unit and spacing sensitivity

The full sample remains scored even when STA limits which token endings can change. Rows below summarize two distinct gains and the corresponding fold signs. All configurations remain positive on average, with several four-of-five rather than five-of-five sensitivities.

| Cohort / mask | Old LINE → pool | Positive folds | Pool → base refinement | Positive folds |
|---|---:|---:|---:|---:|
| ZL / strict-v1 / witness_matched / ALL_EVA | 0.004395566 | 5/5 | 0.000275871 | 5/5 |
| ZL / strict-v1 / witness_matched / STA_STANDALONE | 0.003997876 | 5/5 | 0.000274721 | 5/5 |
| IT / strict-v1 / witness_matched / ALL_EVA | 0.004417684 | 5/5 | 0.000250377 | 5/5 |
| IT / strict-v1 / witness_matched / STA_STANDALONE | 0.004022408 | 5/5 | 0.000250797 | 4/5 |
| ZL / uncertain-split-v1 / spacing_matched / ALL_EVA | 0.002587325 | 4/5 | 0.000118147 | 4/5 |
| ZL / uncertain-split-v1 / spacing_matched / STA_STANDALONE | 0.002531590 | 5/5 | 0.000109304 | 4/5 |
| ZL / uncertain-join-v1 / spacing_matched / ALL_EVA | 0.002765656 | 4/5 | 0.000194257 | 5/5 |
| ZL / uncertain-join-v1 / spacing_matched / STA_STANDALONE | 0.002702893 | 5/5 | 0.000178498 | 5/5 |

The split/join cohorts contain 45 folios and 55,199 characters each, but different token boundaries and bases. Their support overlaps; they are sensitivity checks, not extra replications. Negative folds are retained in the machine-readable summaries. For example, strict IT STA base refinement is positive in four folds rather than all five. Some primary folios worsen: old LINE-to-pool has eight negative folios per witness; pool-to-base refinement has thirteen per witness. All names and losses are saved, with no deletions.

The fixed E035 raised-locus omission changes scores only, not fitted counts. All primary contrasts retain their signs and fold counts; old LINE-to-pool remains 0.004381584 ZL / 0.004405154 IT bits/character, and pool-to-base remains 0.000274740 / 0.000249179. Every sensitivity's original and omitted denominators, weighted means, folios, folds and negative cases are preserved. Sparse annotation coverage prevents interpreting the remaining lines as visually unraised.

## Limits and next scientific question

This strengthens the case for a transferable line-position association in this restricted prediction task. It does not separate scribal habit, abbreviation, allography, lexical structure, templates or other mechanisms. A model can predict a distribution while its causal interpretation is wrong. Physical-fold exclusion reduces memorization across evaluation folios, but repeated adaptive use of the same development material prevents a fresh-confirmation claim.

[E037 design](../experiments/E037_design_brief.md) proposes a composition-preserving conditional reference within exact base and physical folio. E031 established sparse support for that question but did not estimate an effect. Its already visible tables must be disclosed; any conditional reference tail is adaptive descriptive calibration under an exchangeability assumption, not independent discovery. Preserve the failed ZL paragraph-conditioned support gate. No new model grid, main-holdout opening or language search follows automatically. H009 identity and H010/H011 botanical/Hebrew hypotheses remain unresolved. E029 remains deferred.

## Verification and preservation

Eight synthetic scientific tests pass. An initial exact-equality test failed by one floating-point rounding unit before any native run; the original failure log is preserved and only that test's numerical tolerance changed. One shell-quoting attempt to apply the test fix failed before writing code; the saved repair script then succeeded. No scientific protocol or native model changed. A later read-only inspection initially lacked the project import path and used an unavailable report filename/glob; corrected inspection used PYTHONPATH and the located report.

The native run took 9.33s; independent verification 14.50s. The verifier reconstructed source events, both eligibility masks and all 40 fitting-panel snapshots, then checked all 65,226 token-panel rows, 260,904 added probabilities/losses and 1,644,938 numerical comparisons. Maximum absolute difference was 7.11e-15. Baseline M2P probabilities reuse E032's independent audit via exact hashes; M2P was not newly refitted. All 621 previous unique hashes pass. No GPU/Azure, new images, holdout computation or active long-running job.

Evidence: full results, [independent validation](../results/E036/v1/validation.json), tests, preserved initial test failure, artifact seal. Read-only verification: `python tools/verify_pooled_layout.py`. All earlier results remain unchanged.
