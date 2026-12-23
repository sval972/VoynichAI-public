_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E023: most neighboring-similarity scores cannot change under the strict reference

Completed 2026-09-19. [Frozen protocol](../experiments/E023_exact_support_protocol_v1.md), exact results, [independent verification](../results/E023/v1/validation.json). Adaptive follow-up to E022, not independent confirmatory evidence.

## Plain-language explanation

A word can change spelling while its similarity score stays the same. That distinction matters for E022: the within-line exchanges could change word identity in roughly one pair out of ten, but they can change the actual near-neighbor score in only about **one pair out of a hundred**.

We calculated the exact possibilities instead of drawing more random rearrangements. Only 0.65-1.14% of pairs can switch between similar and not similar under the within-line rules. About 89-92% of the observed similar pairs are guaranteed to remain similar under every allowed rearrangement. The test therefore has little freedom to challenge most of that observed pattern.

The exact reference averages retain E022's small positive folio-wide and small negative within-line differences. This rules out random simulation error as the cause of those mean signs, but does not turn the strict comparison into strong evidence that copying or other local structure is absent. Most of its similarity pattern was fixed in advance by the conditioning.

This is a useful methodological result, not a reading of the manuscript: support for changing word identity is not the same as support for changing the statistic being tested. We will retain these calculations and move toward source-backed mechanism comparisons instead of repeatedly changing the reference rules.

## Exact calculation

All E022 observations, cells, units, roles, scopes and folio weights remain unchanged. For each neighboring recipient pair, compute all possible ordered donor-form pairs with their occurrence multiplicities. Different donor cells draw independently. Within one cell, the two recipient positions draw distinct occurrences without replacement; two occurrences may still spell the same word.

If forms u and v have multiplicities n(u), n(v) in the same cell of size N, their ordered-pair weight is n(u) times (n(v) minus 1 when u=v), divided by N(N-1). Across cells the weight is n_A(u)n_B(v) divided by N_A N_B. The subtraction is essential: independent draws would incorrectly allow the same occurrence to occupy both positions.

Each pair law stores integer counts for distance zero, exactly one and greater than one. These sum to the occurrence-pair denominator. A near score is mutable only when its exact probability is strictly between zero and one. We aggregate rational expectations using the original E022 weights; no new shuffles, fitted parameters or data are involved.

## Exact support and residuals

The three identical IT policies remain separately saved but are displayed once. Mutable fractions here use all observed adjacent pairs as denominator. Fixed observed near counts are pairs guaranteed to have distance at most one under every permissible assignment; each is necessarily near in the observed assignment too. Residuals use equal-folio weighting and percentage points.

| View / units | Folio score-mutable | Locus score-mutable | Locus fixed observed near | Exact folio residual, pp | Exact locus residual, pp |
|---|---:|---:|---:|---:|---:|
| IT / strict-v1 / EVA | 771/12676 (6.08%) | 85/12676 (0.67%) | 523/569 (91.9%) | +0.3783 | -0.0457 |
| IT / strict-v1 / STA | 1060/12676 (8.36%) | 145/12676 (1.14%) | 635/707 (89.8%) | +0.1841 | -0.1716 |
| ZL / strict-v1 / EVA | 267/5000 (5.34%) | 39/5000 (0.78%) | 214/233 (91.8%) | +0.2185 | -0.1167 |
| ZL / strict-v1 / STA | 371/5000 (7.42%) | 55/5000 (1.10%) | 259/284 (91.2%) | +0.1725 | -0.1965 |
| ZL / uncertain-join-v1 / EVA | 501/9026 (5.55%) | 59/9026 (0.65%) | 351/386 (90.9%) | +0.2967 | -0.0486 |
| ZL / uncertain-join-v1 / STA | 701/9026 (7.77%) | 102/9026 (1.13%) | 417/470 (88.7%) | +0.1801 | -0.1934 |
| ZL / uncertain-split-v1 / EVA | 530/9828 (5.39%) | 64/9828 (0.65%) | 440/476 (92.4%) | +0.3142 | -0.0598 |
| ZL / uncertain-split-v1 / STA | 743/9828 (7.56%) | 108/9828 (1.10%) | 536/591 (90.7%) | +0.2381 | -0.1833 |

FOLIO near-category support is only 5.34-8.36% of pairs, compared with its earlier identity-affected upper bound of 71.44-78.23%. LOCUS near-category support is 0.65-1.14%, compared with 10.37-14.36% identity-affected. The within-line reference fixes 88.7-92.4% of observed near pairs at score one, with the rest of the many immutable pairs fixed at zero. Passing E022's identity-support gate remains a true recorded result; this audit shows why that gate is insufficient as a measure of endpoint sensitivity.


All exact equal-folio near residuals retain the previous directions: FOLIO +0.1725 to +0.3783 percentage points; LOCUS -0.1965 to -0.0457. The Monte Carlo estimates were adequate to identify these mean signs. Across every endpoint, weighting and scope, saved-minus-exact reference means range from -2.30 to +1.84 saved Monte Carlo standard errors. This is a simulation diagnostic, not a significance test, an assessment of normality, or a population uncertainty interval.

## What these exact results do and do not establish

The pair probabilities and weighted mean are exact under the specified finite-population reference. They do not make the conditional exchangeability assumption historically correct. Folio/topic mixture, writing habits, transcription conventions and chosen endpoint definitions remain possible explanations.

Pairs share donor positions, so their outcomes are dependent. Summing individually attainable minima/maxima gives a marginal envelope, not necessarily an attainable whole-corpus minimum/maximum. These saved envelopes are not confidence intervals. Exact marginal means and mutable counts do not supply joint variance, statistical power, independent sample size or a causal fraction explained by token edges.

A sparse endpoint can still be informative for a sufficiently strong, appropriately expressed alternative; the synthetic E022 controls establish only that narrow calibration. We do not infer that the study is universally powerless. Conversely, the absence of a robust positive residual cannot be promoted to an absence of local copying, meaning or linguistic structure.

## Verification and preservation

All 247,528 saved adjacent-pair laws across 24 configuration/scopes are independently reconstructed, including 237,676 ordered cell-pair laws summed across configurations. A separate implementation uses multiplicity intersections for equality, full dynamic-programming edit distances for one-edit matches and exact rational aggregation. It verifies every per-folio observed count against E022, all support identities, same-cell occurrence exclusion and identical IT policies. All **198 scientific tests pass**, including exhaustive tiny permutations with duplicate forms.

The calculation took 14.20 seconds and independent replay about 15.98 seconds. Output before figures/report was about 12.1 MB. Every E022 and earlier seal, including the preserved storage failure, remains intact. No protocol deviation, new native source, GPU/Azure use, new model, held-out computation or running background job.

## Next research decision

Stop extending this reference family. Keep E022/E023 as a documented measurement and support result, with their negative/conditional interpretations intact. Do not spend main validation/test text on a newly selected endpoint whose practical discrimination has not been established.

The next useful preparation is a bounded audit of a published copy-and-modify generator: source, version, license, seed material, algorithm, randomness and run dependencies. The [E024 brief](../experiments/E024_design_brief.md) requires executable, testable rules before a future mechanism comparison. Any later run should use multiple independently chosen diagnostics and preserve failed predictions; matching a fitted similarity rate alone is not a decipherment or historical identification.
