_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E278: historical abbreviation rates learned without occurrence-level action labels


## Scope and remaining supplied information

Five existing held-page folds;100training occurrences per fold selected by a frozen SHA256 ranking, with no abbreviation/answer-based stratification. Equal observed strings are aggregated, yielding400training groups from500occurrences. Fit receives only observed spelling, count and complete candidate-original prior masses. It does not receive that occurrence's annotated expansion path, target original or target length. Sixty pooled EMupdates per fold, initial marked weights1, literal reference1, ridge1; no rate tuning, positional extension or multistart.

The expansion topology remains supplied from annotated fitting pages, and the known OldNorse source prior remains the earlier90%lexical/10%UnicodeM2EOS model built from expanded training words. Thus the prior contains editorial information in aggregate and repeated vocabulary; this is not entirely unsupervised learning. The topology, base-letter identities, source language and prior would not be available in an unknown Voynich reading. Historical edition, folds and the500targets are repeatedly exposed development material, not fresh independent confirmation.

Every inverse candidate is included, with limits treated as incomplete failures. Continuous weights are used in fitting; final exp(theta) values become declared exact IEEE dyadic Fractions for evaluated channels. Exact rational path sums and the preserved E272candidate priors yield every posterior and complete observed-word likelihood. Uniform and latent channels use identical topology/prior. The earlier supervised-position comparator has different capacity and much more action-labelled training, so it is descriptive rather than a matched annotation-budget experiment.

## Recovery and predictive explanation

|Channel|All words exact|Abbreviated exact|Unchanged exact|Observed support|Wrong posterior≥99%|
|---|---:|---:|---:|---:|---:|
|Uniform pooled|485/500|167/181|318/319|499/500|0|
|Latent pooled|489/500|171/181|318/319|499/500|0|
|Earlier supervised position|492/500|174/181|318/319|499/500|0|

The latent model gains four correct abbreviated words over uniform preferences and remains three below the earlier supervised result. Unchanged recovery stays318/319. Two originals are absent from positive candidate support despite499supported observations; an incorrect alternative can support an observed spelling. No high-confidence wrong output in this sample is not evidence of calibrated confidence.

On the same499finite-support cases, latent complete-surface loss is15.816345226791bits/observed word, versus17.678985852797uniform. Equal-page loss likewise improves: 16.190503305792 versus18.028906042753. Direct RAW remains better at14.034820060146bits/word, and the earlier supervised composed loss is14.712211948469.

One observation has zero evidence; full500-case canonical loss remains infinite for both channels. Full RAW loss is also infinite. The common-support improvement gate was explicitly a restricted diagnostic, not full-density success. It does not overturn E270–E274's predictive constraints or establish a generative account of the writing system.


First chart layout retained; only wider spacing/shorter right-panel labels changed in v2. Numeric values and source inputs unchanged. Both image versions/provenance, visual QA and layout amendment remain.

## Frozen predictions and independent checks

All five100-occurrence fits and500queries completed; all60penalized updates per fold are nondecreasing within the frozen tolerance and improve initial objective≥0.001. Recovery passes475/500overall and163/181changed thresholds, exceeds uniform, and finite-support mean/equal-page density improves. These are development-control gates, not statistical evidence of historical-language identification.

Twenty-seven scientific fixtures pass. Independent reconstruction verifies500sample selections,400observed input groups,30,818training candidate/prior bindings,305likelihood trace values,15selected expected-count/M-step gradients,32,166exact evaluated channel masses and candidate posteriors,1,000truth assessments and1,000complete-density records. Six summary scopes and all registered gates reconstruct. It uses independent suffix/source-count kernels; source/annotation provenance and earlier seals remain unchanged. No corpus or numerical failure occurred.


## Plain-language explanation

**Question.** Can the program learn abbreviation preferences without being told the expansion of every observed training word?

**Approach.** I used a known medieval language and a supplied list of possible abbreviation expansions. The program tried all compatible originals, learned preferences from their probabilities, and was tested on the existing held-page word sample.

**Findings.** It recovers489of500words, including171of181abbreviated words. Learning helps over equal preferences. That removes one requirement from the rate-fitting step, while preserving ambiguity.

**Limitations.** We still supplied the language, possible expansions and a training-word prior containing editorial information. The sample has been used before. One word cannot be explained, and directly predicting the observed spelling still works better. These figures are not Voynich decipherment progress.

**Next step.** E279qualifies a model without supplied expansion spellings. Register its bounded historical test with a known mark inventory and closed dictionary, preserving new-word failures. Only later address unknown literal mappings and source-language competition.
