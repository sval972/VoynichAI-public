# E564 — Raw optical and primary Yale f1r frames pass a fixed geometric test

P1/P2 pass:660mutual strict-ratio correspondences yield362fit pairs/359inliers and298separate geometric checks. Fit inliers and checks each span6source-grid cells, exactly the unchanged minimum. Check median is0.656803working pixels and p95 1.872763; fixed wrong-pair median is310.656485, with gap309.999683above20. All original acceptance gates pass. The fitted original-coordinate relation is approximately a quarter-turn, scale0.54and translation; the frozen full-precision matrix is authoritative.

The maximum check residual is496.094665working pixels, far larger than the median/p95. No correspondence was removed to improve checks. This outlier and the support threshold being met exactly limit interpretation. Global acceptance does not certify local accuracy near a small mark; the median/p95 are descriptive residuals, not calibrated uncertainty bounds. The fixed dimension-only baseline check median472.479692also shows why matching only dimensions would be inadequate.

This is the first native pixel use of the fixed8176x6132raw optical frame; the pinned Yale target is2972x3766. Original uint16samples remain preserved; the1%/99%contrast and longest1536working images serve only geometry. There was no tone, crop, rotation, threshold, mask or model sweep. Twenty-four source-free fixtures pass. The candidate was saved/hash-bound before check metrics and completed outputs before audit. No annotation crop or manual view occurred.

Independent audit confirms direct-strip decoding against Pillow for the full raw sample hash, histogram-derived rank limits versus partition-derived limits, all rowwise tone arithmetic/working pixels,13exact sharedOpenCV feature/match/fit array replays,660scalar residuals, grids/gates/cyclic/dimension baselines and original-coordinate composition. Pillow resize kernels and OpenCV replay are shared; scalar geometry and histogram/range checks are separate. Both guards are clean, about7seconds each. No protected page/text/class/sound/meaning, GPU/Azure/network or decipherment claim.

## Plain-language explanation

**Question.** Does the raw optical picture line up with our existing Yale page photograph?

**Approach.** The fixed matcher fitted some picture details and predicted separate details, then compared them with deliberately wrong pairings.

**Findings.** The two files pass the geometric test. Their frames differ mainly by a turn, size and position. This gives us a usable candidate map between photographs.

**Limitations.** A few checks are badly wrong, and the overall score does not guarantee accuracy at a particular tiny mark. Matching photographs does not tell us what a character means.

**Next step.** Verify the separate annotation-file-to-Yale map, then measure local geometric support around the three previously selected ambiguous marks. Transfer no detailed mark comparison until that chain has passed its own checks.
