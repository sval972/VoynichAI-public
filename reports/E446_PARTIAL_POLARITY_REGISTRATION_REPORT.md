# E446 — Partial-frame polarity controls pass

K1–K4 pass; joint readiness is true. Both controlled partial frames are accepted within0.076pixel at nine fixed probes; all three negative cases are refused. No native image or text was used. This qualifies the declared fixed inversion and annular missing-area setup, not undocumented author processing or native glyph truth.

| Case | Matches | Fit inliers | Check pairs | Check p95 (px) | Known-map maximum error (px) | Decision |
|---|---:|---:|---:|---:|---:|---|
| positive_partial1 | 381 | 173 | 208 | 3.34475029576744e-05 | 4.708471172047487e-06 | ACCEPT_FIXED_AFFINE |
| positive_partial2 | 224 | 116 | 107 | 0.29864391168595555 | 0.07565961048412542 | ACCEPT_FIXED_AFFINE |
| negative_blank | 0 | 0 | 0 | None | None | REFUSE_FIXED_AFFINE |
| negative_unrelated | 2 | 0 | 1 | None | None | REFUSE_FIXED_AFFINE |
| negative_repeating | 0 | 0 | 0 | None | None | REFUSE_FIXED_AFFINE |

The estimator and acceptance gates are unchanged from E441. Two768-square worlds generate512-square cropped references with a fixed annulus165–235pixels, bright inverse pixels inside and black outside. Source-only inversion is fixed in advance. The second target uses an independent Pillow affine warp. Fit arrays are bound before geometric checks, completed outputs before audit. Thirteen fixtures pass. No sweep or new image view occurred.

The audit replays65 arrays exactly and independently recomputes607 scalar residuals, grid partitions, quantiles, determinants and true-map errors to1e-10. OpenCV detector/matcher/RANSAC and Pillow decoding remain shared; scalar calculations are separate. Producer body5.07seconds; guarded producer/audit7.02/5.06seconds, no physical storage faults. Raw synthetic references and working derivatives are separate preserved artifacts.

Inference: the bounded method is ready for a separately registered native partial-image comparison. Limits: synthetic textures are richer than handwriting; no blur/upsampling/background subtraction qualification, dated tracing-image binding or independently interpreted letter labels. A real-image refusal remains limited method failure. E443 decoration placement and E445 reference handwriting vicinity remain unchanged.

Next: E447 fixed processed P1 reference versus a mechanically selected institutional TRAIN context, source-only inverse grayscale, longest side1536 and unchanged estimator/gates. Freeze region geometry before fit; do not move it to a pleasing glyph. No protected values, class or transcription features, model update, GPU, Azure, contact, publication or reset.

## Plain-language explanation

**Question.** Can we match a cropped, partly hidden picture with reversed light and dark pixels to its original?

**Approach.** We built two examples with known locations, plus blank, unrelated and repeating examples. The method had to predict locations beyond those it fitted.

**Findings.** It recovered the two known maps closely and rejected all three negative examples. Replay and a separate calculation checked the results.

**Limitations.** The real reference has additional processing and coarse pixels. These tests do not prove that its outlines are real letters or reveal what they mean.

**Next step.** Apply the same settings once to the existing training reference and original, retaining either success or failure.

[Protocol](../experiments/E446_PARTIAL_POLARITY_REGISTRATION_PROTOCOL.md), [summary](../results/E446/v1/summary.json), audit.
