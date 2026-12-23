# E452 — Eligibility-before-cap controls pass

K1–K4 pass after a separately frozen narrow auditor correction. Both known maps accepted within0.050pixel and all three negatives refused, despite deliberately offset target eligibility areas. No native values or views. This qualifies the declared feature-selection procedure on limited controls, not original-image unit truth.

| Case | Matches | Fit inliers | Checks | Check p95 px | True-map max px | Decision |
|---|---:|---:|---:|---:|---:|---|
| positive_eligible1 | 937 | 459 | 478 | 3.39166936020707e-05 | 5.755625949017089e-06 | ACCEPT_FIXED_AFFINE |
| positive_eligible2 | 532 | 276 | 255 | 0.23819081770958975 | 0.04996060140119579 | ACCEPT_FIXED_AFFINE |
| negative_blank | 0 | 0 | 0 | None | None | REFUSE_FIXED_AFFINE |
| negative_unrelated | 2 | 0 | 1 | None | None | REFUSE_FIXED_AFFINE |
| negative_repeating | 0 | 0 | 0 | None | None | REFUSE_FIXED_AFFINE |

The [tagged OpenCV implementation](https://raw.githubusercontent.com/opencv/opencv/4.13.0/modules/features2d/src/sift.dispatch.cpp) applies feature limiting before its pixel-mask filter. We detect without that limit, filter eligible positions, sort response with deterministic ties, cap3000 eligible candidates, then compute descriptors. Other feature thresholds, matching and fit/check acceptance remain unchanged. Web representation preserved, no acquired-source-byte/runtime-source equivalence claim. Source support erosion4px; target support uses known map shifted(+12,−14), expanded38px. Masks select features without changing image pixels.

Fifteen fixtures pass. Fit candidates bound before checks and completed outputs before audit. Exact replay of85 arrays plus independent candidate filtering/sorting/cap and1471 residual calculations, grids/quantiles/determinants/probe errors<=1e-10. Shared OpenCV detector/descriptor/fit and mask generation explicit; scalar selection/geometry separate. Initial auditor stopped because its inner candidate-record loop shadowed the metrics dictionary. Original code/log/failure retained; V2 only renames the variable, frozen before rerun. Producer/criteria/results unchanged. Guards6.95seconds producer,2.92seconds failed audit,7.01seconds corrected audit; no physical storage events.

Inference: ready for one separately frozen native eligibility trial. Limited synthetic textures, known approximate area priors, descriptor competition and unknown native reference map remain constraints. A mask may omit true matches; native refusal stays a bounded result, not no relationship. No protected/class/transcription features, source or model/witness/tokenization change, GPU/Azure/contact/publication/reset.

Next: E453 same E447 working pixels; source original black-exclusion support nearest-mapped/eroded4working pixels. Target support derives from the frozen nominal reference→Yale map and expands the pre-existing200Yale-pixel margin after working conversion. Freeze geometry/masks before matching and audit all mask pixels independently; no new region/threshold sweep. If accepted/audited, separately inspect sameID1 through the checked map.

## Plain-language explanation

**Question.** Can we prioritize comparable picture details without trusting an exact initial location?

**Approach.** We selected eligible details before limiting their number and tested known pictures with deliberately imperfect area masks, plus negative examples.

**Findings.** Both known locations were recovered closely; blank, unrelated and repeating examples were rejected. A corrected audit confirmed selection order and calculations.

**Limitations.** The real reference's location is still uncertain. These controls do not identify letters or prove the real images will match.

**Next step.** Apply the fixed selection method once to the existing real images, with masks and acceptance checks recorded beforehand.

[Protocol](../experiments/E452_ELIGIBILITY_BEFORE_CAP_CONTROLS_PROTOCOL.md), audit, preserved audit correction.
