# E036 design brief: general line preference versus base-specific choices

2026-09-21. Design only, not frozen or run. E035's single raised-comment locus does not account for most saved E032 improvement, but annotation absence cannot identify visually unraised controls.

## Plain-language explanation

Does a general rule such as “m is more likely at the end of a line” predict the spellings better than memorizing separate preferences for each preceding-letter sequence? And once the general preference is known, do those individual sequences still help? This can distinguish predictive explanations, though it cannot determine the signs' sounds or meaning.

## Bounded model comparison

Reuse E032's four cohorts, two masks, five training development folds, original-string M2P probabilities and source-preserving score rows. Keep the existing five models unchanged. Register only four added choice models, with the same positive smoothing strengths and no search: global line-role pool; global paragraph-marker pool; line-role pool followed by base-by-role counts; paragraph-marker pool followed by base-by-marker counts. All counts come from each saved fitting fold or an independently reconstructed fitting frame.

A pooled role probability shrinks toward the global m rate; a base/covariate cell shrinks toward that pooled role, using fixed strength20. Thus unseen bases can inherit a generic line preference. The paragraph alternatives use the same hierarchy/capacity; marker absence stays unknown. Preserve original baseline r/m pair mass and all other characters as before. Do not fold r/m or condition intervention eligibility on the observed ending.

Primary comparisons should separately report pooled-line versus frozen BASE/LINE/M2P and pooled-marker, then added base-cell contribution beyond pooled-line. This is a new prospective hypothesis after E032, not an E032 correction or independent confirmation. Include seen/unseen bases and every original fold/folio, negative contrasts, realized capacity, standalone/spacing panels and the E035 fixed raised-locus omission as a descriptive sensitivity only. No fitting change when omitting that locus at scoring time.

Freeze exact formulas, outputs and interpretive criteria before outcomes. Test normalization, pair preservation, unseen-base transfer, balanced null, marker alternative, empty-context backoff and fitting isolation. Independent verification rebuilds fit counts and every added probability/loss from sealed input records. No GPU/Azure or token-length model; expected short CPU study. Whatever wins remains a statistical spelling/layout predictor, not allography, abbreviation, a language, or decipherment. Keep unsuccessful models and do not extend the hierarchy afterward.
