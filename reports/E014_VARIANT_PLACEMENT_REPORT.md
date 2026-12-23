_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E014: abbreviation placement after fixing word identity

Completed 2026-09-19. [Frozen protocol](../experiments/E014_variant_protocol_v1.md); [results](../results/E014/v1/results.json); [independent verification](../results/E014/v1/validation.json).

## Plain-language explanation

The previous experiment found stronger neighboring word-edge association in abbreviated historical text than in the corresponding expanded text. We asked whether this depends on the precise places where different abbreviated spellings are used.

We kept the expanded word sequence unchanged. When the same expanded word had several abbreviated spellings, we reassigned those observed spellings among its occurrences. A second version allowed moves only within the same original page occurrence. Every word remained intact, and no new spelling was invented.

Most of the original abbreviated-versus-expanded difference remains after these moves. The observed arrangement is slightly stronger than the shuffled averages, but the main gap does not disappear. This means the word sequence and the observed spelling inventory can preserve much of this **one statistic** without reproducing every original choice of abbreviation.

There is an important limit: many words have only one observed spelling and cannot change. The unrestricted scheme can affect about 39% of neighboring pairs; the page-restricted scheme about 11%. We therefore cannot say that context never matters or that a word-by-word mechanism explains the entire writing system. This result narrows a structural question; it is not a translation or an explanation of Voynich by itself.

All 400 assignments, over five million saved donor indices, their statistics and 118 tests independently pass. Next we will compare short, equally sized windows from the historical control and the Voynich training text, keeping unit and source differences explicit.

## Frozen conditional references


W groups by the exact expanded word across the selected work. WP adds the original page-event occurrence, without merging equal printed labels. The complete observed abbreviated token is reassigned within each cell. Each reference preserves expanded word identity/order and cell-specific abbreviated form counts; WP also preserves each page's token multiset. Only cells with multiple abbreviated forms consume random draws. Whole tokens retain their joint initial/final structure and length.

| Support | W: word | WP: word + page |
|---|---:|---:|
| All conditioning cells | 13,957 | 35,148 |
| Cells with multiple full abbreviated forms | 557 | 803 |
| Occurrences in those cells | 19,655 | 6,129 |
| Cells with variable initial/final endpoints | 346 | 687 |
| Occurrences in endpoint-variable cells | 16,895 | 5,613 |
| Adjacent pairs that can change relevant endpoints | 18,655 | 5,190 |

Both pass the prospective minimum of 100 endpoint-variable cells, 1,000 occurrences in those cells and 1,000 affected pairs. The gate establishes perturbation support, not independent historical samples. W can affect 39.02% of pairs and WP 10.86%; the remaining pairs are unchanged by construction. Internal spelling variation alone does not count as endpoint support.

## Fixed raw-MI result

Observed abbreviated raw edge MI is **0.084608654 bits/boundary**; expanded raw MI is **0.056457853**. Both exactly reproduce E013. Their difference is **0.028150801**. These are the registered **raw** quantities, not E013's within-run-reference corrected MI.

| 200-reference summary | W: word | WP: word + page |
|---|---:|---:|
| Mean raw MI | 0.083169947 | 0.083821914 |
| Reference standard deviation | 0.000487453 | 0.000369943 |
| Monte Carlo SE of the mean | 0.000034468 | 0.000026159 |
| 2.5–97.5 reference percentiles | 0.082230596–0.084210451 | 0.083187421–0.084561744 |
| Observed minus reference mean | +0.001438708 | +0.000786741 |
| Reference mean minus expanded MI | +0.026712094 | +0.027364061 |


The observed W value lies above all 200 references (maximum 0.084583804). The observed WP value lies slightly above the 97.5th reference percentile but within the sampled range (maximum 0.085105376). These are descriptive positions in the fixed references; no p-value, historical confidence interval or multiplicity claim is made. Monte Carlo SE concerns numerical precision of the reference mean only.

The large raw abbreviated-minus-expanded gap persists in both references. This is not a causal percentage of explained behavior: much of the text cannot change under these conditionings, and expanded word identity preserves ordinary lexical/phrase structure. The residual can reflect abbreviation placement, word position, length, line structure, source heterogeneity or editorial choices. WP limits page-level confounding while perturbing fewer occurrences; the two residuals are not a controlled estimate of a page effect.

## What the result changes

A high neighboring-edge statistic need not by itself require choosing each abbreviation according to its immediate neighbor. The existing expanded word sequence and observed word-specific spelling alternatives preserve most of this selected control's raw gap. However, these references are not complete word-local generative models, and they do not show that context is irrelevant. The small residual is retained rather than dismissed, and the immutable material limits power.

This informs H003/H007 controls without establishing or rejecting a shorthand family. It does not compare Voynich numerically to this source, infer the meaning of any Voynich symbol, or select a language. One work, a selected editorial subset and unresolved historical glyph units still constrain generalization. No novelty claim.

## Verification and next step

An independent implementation reconstructs exact-word/page cells and relevant-endpoint support from E013 records. Indexed Fisher–Yates replay checks every saved little-endian donor assignment: **400 references and 5,156,800 mutable donor indices**. Bijections preserve token multisets, word identity and WP page membership; every edge joint table, alternate entropy identity, reference summary and E013 endpoint agrees. All **118 scientific tests** and earlier frozen hashes pass.

Numerical run: **36.65 seconds**, local CPU. Compact assignments are source occurrence indices, not republished full text. The scientific figure was visually reviewed. No protocol change, failed numerical run, new package, GPU, Azure, main-holdout access or external publication.

Next: [E015 matched-window design brief](../experiments/E015_design_brief.md). Use equally sized source-contiguous word windows and reversible unit sensitivities to connect the historical controls back to the existing Voynich training analysis. Keep E011's models fixed while assessing this comparison.
