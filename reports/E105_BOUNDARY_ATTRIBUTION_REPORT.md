# E105 conserved boundary prediction contributions

2026-09-30. Descriptive development analysis; no translation or language attribution.

## Plain-language explanation

**Question.** Which written endings and beginnings account for the prediction improvement we found in Voynich text?

**Approach.** We opened the saved predictions, without training another model, and added up where the larger predictor helped or hurt. Every total includes the losses as well as the successes. The same passages occur in several samples, so these are counts of evaluated occurrences, not counts of distinct manuscript words.

**Finding.** In both transcriptions, the biggest positive pair is a word ending in the transcription symbol `y` followed by one beginning with `q`. But other combinations involving those symbols lose predictive accuracy. There is also a positive contribution from pairs involving neither of these symbols. A large positive example alone therefore gives an incomplete account of the result.

**Limitations.** EVA letters are transcription labels, not proposed sounds. An accounting of the old model does not show what would happen if we removed a rule, and it cannot establish grammar or meaning. Both transcriptions describe the same manuscript; they are not independent historical examples.

**Next step.** Fit a fixed, much smaller predictor that only adjusts the chance of an initial `q` according to whether the preceding word ends in `y`. Compare its complete probability distribution with the old predictors on the existing development folds. Preserve a negative result and do not search for a better pair.

## Registered scope and accounting

[Protocol](../experiments/E105_boundary_attribution_protocol_v1.md); [registration](../data/metadata/E105_preregistration.json); [validation](../results/E105/v1/validation.json).

Use every budget512 prediction from E017 strict IT/ZL EVA/STA and E103 Latin/English: 5 folds x16 repetitions x192 boundary occurrences =15,360/source,92,160 total. No new text, fit, permutation, significance test, or main-holdout exposure. The 80 draws overlap within each source.

For occurrence i, g_i = CTX log loss minus EDGE log loss = log2(P_EDGE/P_CTX). A cell's mean divides its gain sum by its own occurrence count. Its contribution divides by the complete partition count. Contributions sum to the original overall mean in every grouping dimension. Positive and negative parts are retained. KNOWN filters unknown target occurrences without renormalizing saved probabilities.

|Source|All-target mean gain, bits/boundary|Known-target N|Known-only gain|Sum positive gains, bits|Sum negative gains, bits|
|---|---:|---:|---:|---:|---:|
|IT EVA|0.100670|15,353|0.101025|4319.450|-2773.166|
|IT STA|0.052349|15,334|0.054254|3811.159|-3007.076|
|ZL EVA|0.096903|15,355|0.097627|4343.094|-2854.664|
|ZL STA|0.059232|15,342|0.060875|3969.568|-3059.770|
|Latin|-0.117727|15,349|-0.117068|2556.241|-4364.523|
|English|-0.052555|15,360|-0.052555|3400.869|-4208.119|

The full tables include every ending, beginning, pair, context tuple and fold for ALL and KNOWN. Top-five lists use absolute signed sums with fixed tie ordering; they are descriptions, not confirmatory feature selection. STA units retain their code and documented spelling; they are not silently merged into EVA characters.

## Predeclared EVA focus

The literal q-target and y-ending bins were motivated by E067/E068 before E105 summaries. Both predicted net-positive marginal contributions occur:

|Source|q-target contribution|Other-target contribution|y-ending contribution|Other-ending contribution|
|---|---:|---:|---:|---:|
|IT EVA|0.050250|0.050419|0.035937|0.064733|
|ZL EVA|0.054296|0.042607|0.039927|0.056976|

These are two different partitions. Adding across the q-target and y-ending columns would double-count overlapping occurrences.

|Previous ending / next beginning|IT N|IT contribution|ZL N|ZL contribution|
|---|---:|---:|---:|---:|
|y / q|2020|0.080788|2248|0.087992|
|not y / q|696|-0.030538|769|-0.033695|
|y / not q|4704|-0.044852|4684|-0.048065|
|not y / not q|7940|0.095271|7659|0.090672|

Each source's four rows sum to its all-target mean. The y/q pair itself averages +0.614311 bits in IT and +0.601224 in ZL. The two mixed cells are negative; the neither cell is positive. This is consistent with useful discrimination of the combination, including its absence, rather than benefit confined to observed y/q pairs. It is an interpretation of fitted losses, not an identified generating mechanism.

In STA, the documented spellings y and q have codes A2 and D1. Their ordered pair contributes +0.072545 IT and +0.082416 ZL. This exceeds the corresponding net total because other cells subtract from it. Ratios of such contributions to a small signed net total would not be meaningful percentages explained.

Other large positive EVA contributions include IT r/a (+0.026549), IT n/c (+0.024770), ZL n/c (+0.028643) and ZL y/l (+0.020320). Negative examples include IT y/c (-0.027915) and ZL y/c (-0.035129). These examples do not authorize testing a selected growing list of rules as though it were preregistered.

English illustrates cancellation too: s/a contributes +0.014227 and f/t +0.008450, while its overall gain remains negative. E104 already showed that negative raw gain can still beat conditional references. Neither an isolated positive pair nor a negative aggregate establishes absence or presence of language.

## Verification and limits

Seven scientific tests passed. An independent implementation reconstructed all92,160 occurrence records from original probability ratios; checked3,660 cells,72 top tables, literal/STA labels, partition denominators and original source score agreement; and verified6,494 prior unique hashes. Floating sums agree within1e-9 at the sum level and the production original-mean checks within1e-11. No source probabilities were changed. The verifier shares generic JSON/hash readers but not the aggregation implementation.

This is repeatedly exposed development material. The large count of sampled occurrences is not an effective independent sample size. No confidence interval or population claim is made. An attribution is not an ablation: removing a feature would change fitting, smoothing and other predictions.

## Decision

Retain the previous predictive result, now with its cancellations visible. Register one compact q/y factor model and one ending-only compression comparator, using both witnesses and both fixed unit systems. No pair search, threshold tuning, extra reference family or main-holdout release. A successful compact model would establish sufficiency of a restricted predictor at these budgets, not a decipherment or causal writing rule.
