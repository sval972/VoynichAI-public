# E448 — Documented processing controls pass

K1–K4 pass; both planted partial-image maps accepted within0.068pixel, all three negatives refused. Fourteen fixtures pass. The exact preserved E433 recipe executed separately on all five raw synthetic targets produces byte-identical JPEGs; working target pixels also agree. This qualifies declared software conformance and limited synthetic matching, not E444's processing history or physical UV photography.

| Case | Matches | Fit inliers | Check pairs | Check p95 (px) | True map max error (px) | Decision |
|---|---:|---:|---:|---:|---:|---|
| positive_processed1 | 292 | 147 | 145 | 0.004511426886509009 | 0.005589525374104328 | ACCEPT_FIXED_AFFINE |
| positive_processed2 | 189 | 72 | 117 | 0.4281589820134576 | 0.06709671514175097 | ACCEPT_FIXED_AFFINE |
| negative_blank | 0 | 0 | 0 | None | None | REFUSE_FIXED_AFFINE |
| negative_unrelated | 3 | 0 | 2 | None | None | REFUSE_FIXED_AFFINE |
| negative_repeating | 0 | 0 | 0 | None | None | REFUSE_FIXED_AFFINE |

Raw target, generated target JPEG/pixels, processed/masked/JPEG85 reference and every fitted array remain separate. Fixed background subtraction/normalization/sharpening/floor18/JPEG85 is the one source-backed candidate. Original parameters, known maps, annular missing areas, estimator and gates are frozen. No processing parameter sweep. Fit arrays bound before checks; completed outputs bound before audit.

Audit exactly replays65arrays and independently checks484scalar residuals, grid assignments, quantiles, determinants and known-map probe errors to1e-10. Original script conformance uses the same OpenCV implementation, not an independently implemented filter or physical-image truth. Producer body8.29seconds; run/audit guards10.89/8.97seconds, no physical storage faults. No native values, manual views, protected text, class/gloss features, model update, GPU, Azure, contact, publication or reset.

Inference: ready for one separately registered real processed-reference comparison using this declared target processing. Limits: synthetic texture richness, grayscale-as-RGB fixture sources, relative blur scale, missing-area processing order, lossy compression and unknown native reference history. E447 inversion-only failure is not replaced. A new native refusal must remain limited method failure; no parameter/region tuning to obtain acceptance.

Next: E449 unchanged source/reference and target area, source ordinary grayscale and target documented full-region processing before longest1536 working resize. Freeze this stage and test RGB channel conversion explicitly. If accepted/audited, consider a separate same-ID1 original-image projection; no original units/classes or meanings yet.

## Plain-language explanation

**Question.** Can the documented picture-cleaning recipe help match a partly hidden reference to its source?

**Approach.** We generated known examples and difficult negative examples using the preserved recipe. We also ran the original script separately and compared its files exactly.

**Findings.** Both known locations were recovered closely, all negative examples were rejected, and the generated files matched the original script.

**Limitations.** We do not know whether this recipe created the real reference. A successful picture match still would not identify letters or translate words.

**Next step.** Try this single declared recipe once on the same fixed training image area, retaining either outcome.

[Protocol](../experiments/E448_DOCUMENTED_PROCESSING_CONTROLS_PROTOCOL.md), [summary](../results/E448/v1/summary.json), audit.
