# E1366 — Does the break label help predict word counts?

Cycle 59 block 1. Freeze before opening numeric endpoints.

## Bounded choice

1. Select proper predictive counts for a preceding/final line pair given its break label versus a blind mixture of the exact same count distributions. The result determines whether a role-conditioned spelling-generation comparison merits compute.
2. Generate role-conditioned spellings immediately. Park until the count prediction is established. E1131's fixed count-law generation and E1356's spacing profiles already miss recurrence.
3. Reopen physical wrap. Park the closed E1146 panel.

E1365 supplies observed counts for length adjustment. This study predicts both counts, which enter only as outcomes. E1129 shared a latent extent across a group and did not distinguish endpoint categories. Neither gives the decision here.

## Predictive laws

Use all 337 E1365 ledger pairs in E1364 groups containing both MARKED and GAP, including pairs excluded from E1365's conditional forecast. Both models know this sampling condition and the preceding/final slots. MARKED is the annotated break category, not an independently measured physical role. FIT uses the original five folds and excludes every group in a query fold. For each slot and category, fit the mean of excess word count K−3 under a negative binomial with shape 2, as in E1128. Each component generates both counts independently given its category. ROLE uses the supplied break label. BLIND mixes the identical two joint laws with the add-one-smoothed category proportions estimated outside the fold, keeping a single latent category per pair. Neither receives the glyphs, lengths or words of the target. Both define proper joint laws. A gain would establish conditional predictive information in the transcription category and can also arise from annotation practice.

Before effects require at least five fitting pairs across three groups for each category in each active fold and view, plus positive mean excess for each fitted cell. On failure emit support only. Equal-group means of ROLE minus BLIND bits per pair, and the separate final-count marginal gain in bits per final line. Require each mean >.05 with both lower endpoints >0 in both witnesses for ROLE_PREDICTS_COUNTS. Mirror for BLIND_PREDICTS_COUNTS. Label GAIN_SMALL only if all four ranges lie within [−.05,.05]. Otherwise UNRESOLVED. Use 2,000 paired physical-group bootstrap draws per view, seeds 1366000/1. Retain per-category scores and the expected drop contrast averaged across evaluated groups as diagnostics. A count-score win is a gate for the subsequent generation question, without implying calibrated recurrence.

## Inputs and verification

Use one phase-matched E1365 numeric output per phase and the established TRAIN fold metadata. Verify archived original support, unique ordered endpoint IDs, count bounds and same-group TRAIN roles. Fit producer means from pooled sufficient statistics less the fold, auditor from direct filtering. Compare direct log likelihoods to exact rational probability formulas and separately replay the group bootstrap. No spelling generation, old verifier reruns, raw/protected data, images, retrieval or page reading. At most 60 seconds and 4 MiB input/output per phase. Keep exclusive journals, preserve failures and retire unused passes.
