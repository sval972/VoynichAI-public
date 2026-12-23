_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E017: ending context predicts Voynich beginnings, with important calibration limits

Completed 2026-09-19. [Frozen protocol](../experiments/E017_prediction_protocol_v1.md); [results](../results/E017/v1/results.json); [independent verification](../results/E017/v1/validation.json).

## Plain-language explanation

We asked a narrow question: if a model already knows the rough lengths of two neighboring words, does seeing the first word's ending help it guess the next word's beginning? We trained small, fixed predictors and checked them on pages excluded from fitting. Each source received the same amount of fitting and evaluation text.

The extra ending clue improves average Voynich prediction across every fixed transcription and symbol choice. With the larger fitting sample, the benefit is about **0.052 to 0.101 bits per boundary**: a small but measurable reduction in prediction surprise. Some individual page groups and samples still lose, so this is not a pattern that helps equally everywhere.


All 148 tests pass, and a separate implementation reconstructed all 540,672 real and artificial boundary predictions. This strengthens the case for retaining previous-ending context in our compact Voynich baseline. It does not translate anything, identify a language, or show that ordinary language or abbreviation systems are ruled out. The next step is to improve the breadth and provenance of the historical comparisons, keeping these predictors fixed.

## Design and preserved distinctions

All 16 E015 configurations and exactly the same candidate four-word pools are retained. Native data stay inside the 47-group main training partition and use the existing five development folds. Historical page-event IDs are assigned to five folds by a frozen hash rule. Every fold meets the prospective minimum: 512 fitting windows from at least four groups and 64 evaluation windows from at least two groups. No fit and evaluation source groups overlap. An adjunct identity audit finds no repeated printed historical page labels among the accepted E013 records; it does not identify every page as an independent manuscript.

Each fold has 16 fixed samples. The 128-window fitting sample is nested in the 512-window sample; evaluation uses the same 64 windows (192 real boundaries) for both budgets. Comparisons preserve the same indices across representations. The 80 evaluation samples per configuration reuse text: they are sampling diagnostics, not 80 independent manuscripts.

U predicts from target frequencies alone. CTX adds preceding and next word lengths capped at three units, plus boundary position within the four-word window. EDGE adds the preceding final unit. All use the same fixed additive/backoff settings. Output vocabulary comes only from fitting text, with an explicit bucket for unseen evaluation outcomes. Lengths and observed previous text are supplied; spaces, stopping and meanings are not predicted. Historical C counts codepoints and M groups following combining marks; neither is an established historical glyph alphabet.

Primary gain = CTX log loss minus EDGE log loss, in bits per boundary. Positive means this fixed additional context helps. It is not automatically true conditional mutual information; the [E016 methodological note](../literature/notes/E016_reference_methods.md) derives the approximation-error terms. The unseen bucket changes the scoring task for rare targets; the frozen known-target sensitivity uses unchanged probabilities without renormalization.

## Every fixed alternative

Means over 80 fixed samples. Identical IT policies are displayed once; all remain separately saved. Known-target columns use their actual pooled denominator. Unknown rates are percentages of the repeated evaluation examples, not unique manuscript tokens.

| Source / unit | Gain, 128 windows | Gain, 512 windows | Known-only gain, 512 | Unknown targets, 512 |
|---|---:|---:|---:|---:|
| ZL strict / EVA | +0.035137 | +0.096903 | +0.097627 | 0.0326% |
| ZL strict / STA | +0.006952 | +0.059232 | +0.060875 | 0.1172% |
| ZL split / EVA | +0.042771 | +0.099356 | +0.099789 | 0.0391% |
| ZL split / STA | +0.015702 | +0.063229 | +0.065144 | 0.1432% |
| ZL join / EVA | +0.031801 | +0.091253 | +0.091352 | 0.0326% |
| ZL join / STA | +0.005170 | +0.060879 | +0.062984 | 0.1562% |
| IT all policies / EVA | +0.032554 | +0.100670 | +0.101025 | 0.0456% |
| IT all policies / STA | +0.001079 | +0.052349 | +0.054254 | 0.1693% |
| CW abbreviated / codepoints | -0.030255 | -0.064840 | -0.062976 | 0.4167% |
| CW abbreviated / mark groups | -0.019183 | -0.050067 | -0.046270 | 1.0677% |
| CW expanded / codepoints | -0.055276 | -0.088262 | -0.084264 | 0.4362% |
| CW expanded / mark groups | -0.055276 | -0.088262 | -0.084264 | 0.4362% |


The plotted thick intervals are 2.5-97.5 sampling percentiles; thin lines are full ranges and black ticks are fold means. None is a population confidence interval. ZL strict STA has a negative larger-budget mean in fold 2 (-0.033460) despite its positive overall mean (+0.059232). The five ZL strict EVA fold means are all positive; all five historical larger-budget fold means are negative in each retained configuration. Individual sample extremes and every fold are retained in the machine-readable summaries.

All 96 source/unit/budget comparison groups have positive mean Voynich-minus-historical gains (+0.020261 to +0.188931). Only 27 of 96 have positive differences in every one of their 80 nominally indexed samples. These indices do not match content or independent historical populations. The known-target sensitivity retains the mean directions; unknown symbols alone do not explain this result.

### Full losses and support at 512 windows

Lower loss is better within a given representation. Different source/unit alphabets make absolute losses unsuitable as a direct language ranking. Nominal EDGE capacity below counts occupied contexts times (alphabet size minus one); it is not effective degrees of freedom.

| Source / unit | U loss | CTX loss | EDGE loss | Mean fit alphabet, including unknown | Mean nominal EDGE extra parameters | Unseen edge contexts |
|---|---:|---:|---:|---:|---:|---:|
| ZL strict / EVA | 3.005248 | 2.939542 | 2.842639 | 14.96 | 1185.9 | 2.070% |
| ZL strict / STA | 3.189437 | 3.088669 | 3.029438 | 21.18 | 2466.9 | 3.151% |
| ZL split / EVA | 3.114228 | 3.023376 | 2.924020 | 15.61 | 1660.2 | 2.923% |
| ZL split / STA | 3.287140 | 3.148840 | 3.085610 | 21.79 | 3240.3 | 4.062% |
| ZL join / EVA | 3.040489 | 2.990924 | 2.899671 | 15.61 | 1210.1 | 1.986% |
| ZL join / STA | 3.216598 | 3.136620 | 3.075742 | 21.60 | 2481.2 | 2.969% |
| IT all policies / EVA | 3.080730 | 3.012590 | 2.911920 | 16.39 | 1426.2 | 2.533% |
| IT all policies / STA | 3.280488 | 3.165586 | 3.113236 | 23.46 | 3057.2 | 3.991% |
| CW abbreviated / codepoints | 4.332321 | 3.976341 | 4.041181 | 38.38 | 11805.0 | 6.686% |
| CW abbreviated / mark groups | 4.918918 | 4.451602 | 4.501670 | 68.25 | 29394.2 | 11.654% |
| CW expanded / codepoints | 4.235858 | 3.913657 | 4.001919 | 36.56 | 7724.5 | 4.681% |
| CW expanded / mark groups | 4.235858 | 3.913657 | 4.001919 | 36.56 | 7724.5 | 4.681% |

For example, historical abbreviated codepoint CTX improves over U by 0.355980 bits/boundary, whereas EDGE improves over U by 0.291140. Its negative primary gain means EDGE loses to the stronger CTX comparator; it does not mean the source is unpredictable or all context is harmful. Capacity, unseen contexts, symbol frequencies and length-feature distributions remain unmatched.

## Synthetic calibration and its warning

Artificial windows contain four four-symbol tokens. Independent controls use uniformly random symbols. Coupled controls copy the previous ending into the next beginning with probability 0.25, otherwise drawing uniformly. The 128 generated streams use fixed seeds, alphabets of 8 or 32 symbols, and the exact same predictors. Each is evaluated on independently generated windows. No model setting was changed after seeing calibration.

| Alphabet | Coupling probability | True population MI | Mean gain, 128 | Mean gain, 512 |
|---|---:|---:|---:|---:|
| 8 | 0.0 | 0.000000 | -0.067285 | -0.040062 |
| 8 | 0.25 | 0.229311 | +0.110273 | +0.172887 |
| 32 | 0.0 | 0.000000 | -0.103032 | -0.237954 |
| 32 | 0.25 | 0.554113 | +0.135768 | +0.290834 |


Known coupling yields positive mean gain for both alphabets and budgets. Independence yields negative mean gain. The 32-symbol independent penalty grows from -0.103032 to -0.237954 bits/boundary as the fitting sample grows. Its CTX loss improves from 5.165098 to 5.041184, while EDGE loss changes from 5.268131 to 5.279138. More data does not guarantee monotone improvement for this fixed smoothing rule at every finite budget. Independent integer-rational probability reconstruction confirms this is the specified procedure, not an arithmetic or draw-replay error.

These controls demonstrate finite-data/model-complexity limits. They are not historical-matched surrogates and cannot be subtracted as an unbiased correction to the real scores. Recovering known coupling supports sensitivity only for these generators. Negative historical gain cannot establish absence of underlying dependence.

## Verification, operations and research decision

Independent reconstruction verifies all source pools, group folds, support gates, nested/shared draws, fitted vocabularies and counts, every probability and loss, all 128 synthetic streams and analytic truth labels. Coverage, capacity, 7,680 cross-source rows, 1,600 paired rows and 1,280 learning rows also replay. All 148 scientific tests and every earlier sealed hash pass. No main validation/test text is used. No numerical failure or protocol deviation occurred.

The numerical run took 36.26 seconds locally on CPU, with about 35.4 MB of core saved artifacts before figures. There are 2,560 real fits / 491,520 real boundary predictions and 256 synthetic fits / 49,152 synthetic boundary predictions. All three model probabilities are preserved for each evaluated boundary. Figures were visually inspected. No GPU, Azure or background job is required.

Reproduce into a new empty directory with `python tools/run_matched_prediction.py --output results/E017/reproduction`; audit canonical v1 with `python tools/verify_matched_prediction.py`. Repeat verification preserves its original validation log. The report is sealed separately from numerical outputs.

Retain EDGE_EVA as the previously selected compact native baseline, with STA sensitivity. Do not tune context depth or smoothing to make the historical result change direction. Broaden primary historical source coverage next, resolving provenance and level labels before quantitative comparisons. The old Necrologium export-label discrepancy is an audit target, not a known correction. No translation, language-family exclusion, causal abbreviation percentage or publication novelty is established.
