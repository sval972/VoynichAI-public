# E456 — Consistent low-support crop candidate remains refused

N1/N3 source/fixture/exact chain/mask/replay/scalar checks pass; N2 fails. Twenty-two mutual pairs give nine fit inliers and13geometric checks, with median0.153930/p95 0.316229/max0.418061working pixels. Fit/check support spans five cells each. The candidate passes finite/positive determinant and residual gates, plus the430.334667pixel mismatch gap, but fails preregistered30inlier/20check/6fit-cell/6check-cell requirements. It is a preserved low-support hypothesis, not an accepted map. No gate relaxed or outline transferred.

Same original reference3600×3551 against explicit whole-page processed2412×2375 source, both ordinary grayscale. Target context[761,718,1678,1625],917×907, derived mechanically from the earlier fixed Yale context through checked E442/E455image links. Source working1536×1515/target917×907(no upsampling). Conservative200Yale-pixel prior margin converts to69processed pixels. E452eligible-before-cap settings and source erosion unchanged; no parameter/area sweep.

Candidate original reference→processed relation is approximately x=0.207760628*ref_x+0.000012525*ref_y+843.781831; y=−0.000024674*ref_x+0.207852271*ref_y+801.779301. Full-precision artifact is authoritative; this candidate remains UNQUALIFIED. It differs from published crop scale/origin, which supports a frame-gap hypothesis only at the exploratory level. Neither this map nor the nominal one is original glyph truth.

Twenty-seven fixtures pass. Independently derive3×3fraction frame chain/context/margin, check all6,317,518mask pixels via scalar-form inverse/integral morphology, replay17bundle arrays and independently compute22scalar residuals/statistics/gates/original frame composition<=1e-10. Candidate/outputs bound before check metrics/audit. Shared Pillow/OpenCVfeature/fit replay explicit. Producer/audit guards7.03/4.96seconds, no physical storage faults. No manual views, annotations/class/transcription/protected values, source/corpus/model edits, GPU/Azure/network/contact/publication/reset.

Inference: this source route supplies stronger partial geometric evidence than the prior limited attempts, but it does not meet the frozen support standard. Small consistent sets can still mislead, especially repeated forms/biased masks. Next: separately qualify pixel-patch agreement on known positives, wrong maps, unrelated and repeating images before applying it to this candidate. This is additional evidence testing, not changing E456gates or retrospectively declaring success. A new check must be allowed to reject the candidate; local glyph boundaries/meanings remain unknown.

## Plain-language explanation

**Question.** Can the cropped reference be located in the now-linked processed page picture?

**Approach.** We matched the fixed sources using the controlled area-selection method and kept the original acceptance rules.

**Findings.** Twenty-two details fit one map closely, but there are too few fit/check points and too little grid coverage to pass our rules. The map remains a hypothesis.

**Limitations.** A small consistent set can create false confidence, and no original letter boundary or reading is established. We did not move any outline using this map.

**Next step.** Test a separate pixel-agreement check on controlled examples before letting it examine this low-support candidate.

[Protocol](../experiments/E456_FIXED_PROCESSED_CROP_FRAME_PROTOCOL.md), [metrics](../results/E456/v1/metrics.json), unqualified candidate, audit.
