# The planned branching comparison could not reliably recognize one of its own mechanisms

## In plain language

We asked whether word choices on a line follow a branching arrangement. One rule draws one tree for the whole record. Another lets each word choose an earlier word independently, with exactly the same chance of choosing each earlier position as in the tree rule. Both favor the same spelling relationships and receive the same vocabulary and layout.

Before using manuscript data, we generated six invented collections at the size of the two manuscript readings. When the tree made the data, the planned test recognized it in both collections. When independent links made the data, the fitted rules fell within the practical equivalence band in both collections. The word choices offered thousands of informative positions. Failing to distinguish one of the two known mechanisms under these favorable conditions makes this particular test unsuitable for interpreting a manuscript tie.

The registered decision is **park**. No manuscript spelling was read by this study. This result concerns the sensitivity of the proposed estimator and test. It supplies no evidence for or against a branching structure in the manuscript. The result of E2243 on observed spelling relatives stands.

## Known-answer evidence

The score is TREE minus INDEPENDENT, in bits per retained word with equal physical-group weights. Layout 0 had 4,968 words and layout 1 had 5,023. Each had 679 records in 43 groups. The text was independently invented. Word forms, spellings and parent links use reproducible seeds. The final column uses the true coefficient for diagnosis only.

| Layout and true law | Informative positions | Fitted score | Group range | Fitted decision | Known-strength score | Known-strength decision |
|---|---:|---:|---|---|---:|---|
| 0_BAG | 3068 | 0.000000 | -0.000001 to 0.000001 | EQUIVALENT | -0.000000 | EQUIVALENT |
| 0_INDEPENDENT | 2799 | -0.000013 | -0.002444 to 0.002236 | EQUIVALENT | -0.006335 | NEGATIVE |
| 0_TREE | 2797 | 0.007970 | 0.006136 to 0.009889 | POSITIVE | 0.009923 | POSITIVE |
| 1_BAG | 3184 | -0.000000 | -0.000000 to 0.000000 | EQUIVALENT | -0.000000 | EQUIVALENT |
| 1_INDEPENDENT | 2876 | -0.001792 | -0.004387 to 0.000768 | EQUIVALENT | -0.010201 | NEGATIVE |
| 1_TREE | 2834 | 0.005573 | 0.003214 to 0.007812 | POSITIVE | 0.004777 | OPEN |

The full joint distribution over a 96-assignment problem normalized for all three laws. Exhaustive preorder trees up to seven slots reproduced every edge marginal and likelihood. Eleven tests passed, including a crossing-edge sampler check and signed quadruple counts. The known-strength diagnostic separated independent links more clearly than the common surrogate fit. It does not authorize fitting a new estimator after seeing these outcomes. The favorable challenge uses one corpus per truth and layout. It is a preregistered design screen, not an estimate of general statistical power.

Complete groups, probabilities summarized as score sums, truth seeds, generated-text hashes and estimator coefficients are in results/preparation/20261123_branching_relatives/challenge.json. The original progress file and protocols remain. No native study number, source access or correction was consumed. Next select a genuinely different mechanism or evidence route; do not rerun this challenge, tune the coefficient, change the seed, or send these laws to protected material.
