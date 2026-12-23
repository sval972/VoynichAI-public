# E108 fixed copying trajectories under the local q/y diagnostic

2026-09-30. No new generation or native fitting; descriptive comparison of retained artifacts.

## Plain-language explanation

**Question.** Does the copying program already in our project reproduce the particular neighboring-word pattern that predicts well in the manuscript?

**Approach.** We kept the predictor and the generated texts fixed. We trained on one saved generated text and tested on the other, then reversed them. We repeated this for the original program and the version with its special prefix preference removed. We did not tune the generator to improve the result.

**Finding.** The manuscript's clear prediction benefit is absent from these generator averages: their gains are close to zero or negative. The difference survives both ways of grouping the written units. This gives a more specific description of the mismatch than our earlier broad dependence measure.

**Limitations.** We tested two saved random seeds from one restricted implementation, sharing the same starting material. We cannot conclude that all copying methods fail. The manuscript and generated texts also have different sampling structures. The altered program produces a different trajectory, so corresponding word positions are not controlled individual interventions.

**Next step.** Review the closest published observations and models before preparing a research synthesis. Preserve this fixed control result without adding seeds, selecting new letter pairs or adjusting the program.

## Frozen sources and experimental units

[Protocol](../experiments/E108_generator_qy_protocol_v1.md); registration; [validation](../results/E108/v1/validation.json).

BASE is the E026 adapted default-path original Java implementation, upstream commit a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7. NO_SPECIAL is E068's single guarded previous-dy prefix branch intervention. There is no new Java execution. Each retained trajectory contains1,199 generated-only lines. Excluding the displayed seed line does not remove the influence of all11 internal initialization words. Rules and seed material are externally manuscript-informed.

The complete trajectory is one document. Train512 sampled windows from seed19 and evaluate64 from55; reverse direction; use16 fixed sampling repetitions. Each fitting/evaluation draw has1,024/128 target outcomes. Native E107 uses development folio-group folds, not these synthetic documents. Equal window budgets do not make the source populations or sampling designs interchangeable.

The four source pools exactly reproduce earlier E027/E068 pools: BASE19 has2,186 windows, BASE55 2,162, NO_SPECIAL19 2,154 and NO_SPECIAL55 2,170. Four-word windows never cross generated lines. The E107 CTX/A/R/AR models, smoothing, target positions and q/y spellings are unchanged. Evaluation words never define a fitted alphabet. Selections are identical across unit representations.

## Results

Positive CTX-minus-A means benefit from the adjacent y-ending flag. Positive R-minus-A means adjacent is better than second-neighbor. Positive A-minus-AR means the joint predictor improves further. Each row has2,048 evaluation occurrences across16 overlapping draws.

|Variant|Fit -> evaluation seed|Units|CTX minus A|R minus A|A minus AR|
|---|---|---|---:|---:|---:|
|BASE|19 ->55|EVA|-0.000083|-0.000958|-0.000314|
|BASE|19 ->55|STA IT|0.000625|-0.000568|-0.000366|
|BASE|55 ->19|EVA|-0.000827|-0.001194|-0.001113|
|BASE|55 ->19|STA IT|-0.001227|-0.001632|-0.000850|
|NO_SPECIAL|19 ->55|EVA|-0.008154|-0.002393|0.002207|
|NO_SPECIAL|19 ->55|STA IT|-0.003717|0.000252|-0.000167|
|NO_SPECIAL|55 ->19|EVA|-0.006483|-0.003359|-0.001037|
|NO_SPECIAL|55 ->19|STA IT|-0.007110|-0.004703|0.000359|

STA ZL produces exactly the same encoded pool as STA IT for every one of these four generated texts, verified explicitly. Its complete results are separately retained and equal; these are not independent representation replications. The table therefore displays one of the identical STA results per condition. Units are bits/target boundary; rounding does not indicate significance.

The manuscript E107 CTX-minus-A means are+.053990 IT EVA,+.048938 IT STA,+.053031 ZL EVA,+.049773 ZL STA. All16 compatible native-minus-generator mean contrasts are positive, ranging+.048313 to+.062143. The corresponding R-minus-A contrast differences range+.044970 to+.058080. These are differences of means with different grouping designs, not paired documents or independent draws.

The generator's small positive BASE19->55 STA gain occurs in10/16 draws; the other conditions have5-9/16 positive draws. Known-only results retain the same overall sign patterns. Known target counts range2,033-2,046 of2,048; no fit lacks q. All counts, unknown targets, unseen-cell support, losses and six registered contrasts are preserved in the [complete summaries](../results/E108/v1/summary.json) and [native contrasts](../results/E108/v1/contrasts.json).

The altered trajectories have more negative adjacent gains than BASE in these averages. This is not a direct measurement of the internal prefix branch's causal effect on aligned boundaries. E068 already showed different changes for surface dy/q rates, raw dependence and reference-relative dependence, and documented trajectory divergence. We do not repair the mismatch by changing rules or choosing another seed.

## What the comparison supports

The fixed compact q-event diagnostic adds a specific constraint on this implementation: its saved outputs do not reproduce the native local prediction benefit at the matched window budget. The result does not distinguish language from every possible nonlinguistic mechanism, validate historical word boundaries, or identify a letter value. A later model could reproduce the statistic without reading the manuscript. Publication claims must stay at this narrow level.

## Verification and next step

Independent reconstruction verified26,016 representation-specific pool windows,192 fits,24,576 predictions,98,304 target probabilities,3,684 complete distributions and16 native mean comparisons. Exact rational normalization and binary probability-ratio identities hold. Thirty-seven scientific tests passed and6,629 prior unique hashes remain intact. No main-holdout text, generation, GPU, Azure or download was used. No numerical failure occurred.

Close this numerical branch. A bounded primary-literature audit should identify existing y/qo observations, clarify the original-versus-calibrated generator distinction, and determine which aspects of this accounting and predictor comparison are worth presenting in an internal manuscript. No novelty claim or publication follows automatically from numerical verification.
