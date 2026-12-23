_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E547 — Fixed native-base/primary-Yale image comparison

Frozen frame0 comparison: **P1 FAIL_EXACT_PIXEL_IDENTITY**; **P2 PASS_LIMITED_SPATIAL_DIAGNOSTIC**. All metrics are saved in results/E547/native_pair/pair_comparison.json. No rotation, mirror, offset, crop, fitted transform or alternate page was chosen after seeing results. The primary JPEG is the exact canonical resource declared by the pinned Yale manifest for f1r/canvas1006076; source receipts, raw bytes and hashes remain preserved.

Twelve source-free fixtures and four reused TRAIN-image controls qualified the statistic before the actual comparison. Each control has a same-image JPEG recompression positive and a fixed8-pixel roll negative; all eight expected diagnostic outcomes passed. The unknown-underlay E543 compoundOBJECT2 was excluded before controls. P2 requires fixed ZERO correlation>=.98 and >=.02 above all seven predefined alternatives, with no optimization. This limited photographic diagnostic is not a universal registration guarantee or semantic/folio-label proof. P1 strict pixel equality and P2 conditional limited correspondence remain distinct.

Only the E546 qualified baseframe and primary JPEG were decoded; no other TIFF main-frame/SubIFD pixels or protected pages were opened. Fixed scalar math.fsum audit independently replays every grid/control Pearson/MAE result and pixel equality/hash; shared Pillow image codecs are disclosed. No manual view, OCR, transcription, language model, graph/category interpretation or botanical identification is part of E547. Subsequent E548 observations have separate frozen geometry and exposure records. Guards clean; CPU only, no Azure.


## Plain-language explanation

**Question.** Does the annotation bundle's chosen image line up with the primary Yale scan we intend to study?

**Approach.** We compared the fixed full-size first frame against Yale's fixed image. We also checked predetermined wrong orientations and small offsets, without moving anything to improve the match.

**Findings.** The two registered outcomes above distinguish exact pixel identity from a narrower photographic match. Their numerical calculations have been independently checked.

**Limitations.** Even a perfect photographic match does not identify a letter, prove an annotation boundary, or supply a translation.

**Next step.** If the frozen correspondence gate passes, inspect only the predefined training-page contexts and competing coordinate boxes, recording ambiguity rather than adjusting them.
