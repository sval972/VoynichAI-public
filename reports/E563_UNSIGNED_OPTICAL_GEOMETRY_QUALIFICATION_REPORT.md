# E563 — Unsigned optical decoding and fixed matching qualify on controls

P1–P4 pass jointly: twelve fixtures, three positive known maps, three negative refusals and independent audit. No native optical image pixels were opened. The three accepted synthetic maps have maximum nine-probe errors0.02993,0.07395and0.50097pixels, all below the frozen2-pixel limit. Quarter-turn recovery is less exact than the first two transforms; it is retained without tuning. The flat blank refuses at contrast preparation; unrelated and repeating images refuse matching.

| Case | Decision | Planted-map maximum error, pixels |
|---|---|---:|
| positive_affine1 | ACCEPT_FIXED_AFFINE | 0.029928827648910354 |
| positive_affine2 | ACCEPT_FIXED_AFFINE | 0.07395107318475276 |
| negative_blank | REFUSED_FIXED_CONTRAST_FLAT | None |
| negative_unrelated | REFUSE_FIXED_AFFINE | None |
| negative_repeating | REFUSE_FIXED_AFFINE | None |
| positive_quarter_turn | ACCEPT_FIXED_AFFINE | 0.5009694216476598 |

The conservative reader accepts only the declared single-strip/uncompressed/orientation1/16-bit grayscale layout with exact file extent. Original samples remain uint16. [TIFF6 section19, printed page80](https://www.itu.int/itudoc/itu-t/com16/tiff-fx/docs/tiff6.pdf) specifies unsigned samples as the default when SampleFormat is absent; the reader records that interpretation explicitly instead of rewriting source metadata. The saved web representation and its hash are retained, not claimed byte-identical to a local original PDF. Earlier metadata-only reports remain unchanged.

The geometry derivative uses fixed1%floor/99%ceil integer ranks, clipping and linear integer conversion, then the existing longest-side1536Lanczos rule. It is not calibrated photometry or an ink measurement. No tone sweep, crop, feature-eligibility mask or fitting change. The E441 detector, strict mutual ratios, checkerboard fit/check partition, RANSAC and acceptance gates remain unchanged. No check correspondence is discarded to improve the result. Fits were bound before evaluation and complete outcomes before audit.

The independent audit uses Pillow to read all planted raw samples, full sorted scalar tone arithmetic, exact OpenCV array replay and inherited independent scalar geometry/quantile/probe checks. Shared Pillow/OpenCV kernels are disclosed; there is no independent SIFT implementation or physical-image guarantee. The initial fixture writer's missing channel tag caused three errors before registration; original fixture/stderr remain, writer now states the tag, strict reader unchanged. No native pixel had been opened. Both physical disk guards are clean; producer body about7seconds and audit about9seconds.

## Plain-language explanation

**Question.** Can we handle the high-bit-depth optical file correctly and use a fixed method to match it geometrically?

**Approach.** We tested artificial images with known transformations and images that should fail. We also checked the exact pixel values and the contrast conversion separately.

**Findings.** All planned controls behave as expected, including a90-degree turn. Blank, unrelated and repeating examples do not receive an accepted match.

**Limitations.** Artificial textures are easier than some manuscript photographs. A real-image refusal would mean this method did not qualify the pair, not that the photographs are unrelated. A match would still not translate any writing.

**Next step.** Apply this exact pipeline once to the frozen raw f1r file and existing primary Yale f1r scan. Freeze the fit before evaluating separate geometric-check points. Transfer no mark location or detailed view until the result has been audited.
