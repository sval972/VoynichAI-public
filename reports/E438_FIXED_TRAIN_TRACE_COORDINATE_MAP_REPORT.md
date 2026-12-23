# E438 — All candidate trace coordinates map inside the image

Q1, Q2 and Q3 pass for the registered mechanical coordinate convention. All 19 candidate outlines and 195 vertices map inside the 2412 × 2375 image using the published region-1 transform, with no numerical fitting. Physical trace-to-ink agreement and letter identity remain UNKNOWN. This qualifies a coordinate calculation, not the annotations as ground truth.

The actual source CSV schema is parsed under a new protocol; E437's original unsupported column prediction remains unchanged. Exactly one row identifies paragraph 1. Numeric transform: origin (829.85,787.04), scale 4.6164, offsets (0,0). Mapping is folio = origin + offset + crop / scale. Our interpretation of offsets follows the already preserved viewer's tile placement and coordinate scaling; the selected zero offsets mean this result does not empirically resolve nonzero-offset provenance. Documentary coordinate summary here is below 50 new words per code source, with no quotations.

The declared trace frame is 3600 × 3551. All 19 raw polygon envelopes are contained in that frame, all map inside the candidate image, and all have exact inverse round trips. Sixteen mapped envelopes are contained in the source region-1 envelope; three are not. Those three are retained separately rather than excluded or used to adjust the transform. Envelope containment is weaker than polygon/ink agreement and does not tell us whether a word or sign annotation is correct.

Eight new parser/affine fixtures and 15 existing rectangle fixtures pass before native mapping. An independent audit uses manual integer numerator/denominator arithmetic, separate CSV parsing and independent envelope comparisons to reproduce every mapped vertex and bound exactly. Completed outputs were bound before audit. No image was decoded or viewed in this experiment, and no transcription/classification/role strings were emitted as linguistic features.

The smallest integer candidate ID is 1, selected without class information. Its future envelope-plus-39 display plan is [1296,802,1395,898], a 99 × 96 rectangle with no clipping. This plan was frozen before any later crop or view. A subsequent registered diagnostic may compare that location with its candidate outline; E438 does not perform it. No alternative candidate or fitted transform may be substituted to improve agreement.

Producer body 0.32 seconds; mapping/audit guards 2.95/3.03 seconds with zero physical storage events. No source transfer, protected value, native witness/tokenization change, model update, GPU, Azure, contact, publishing or reset. Original scan/crop provenance, image resolution adequacy, physical units, annotator agreement and language remain unknown.

## Plain-language explanation

**Question.** Can we translate the tracing file's coordinates into positions on the manuscript picture?

**Approach.** We tested the calculation on simple examples, then used the published numbers once for every candidate outline. A separate calculation checked the results.

**Findings.** All 19 outlines land inside the picture. Three reach outside the broader region boundary; we kept them and recorded that difference. We also fixed one location to inspect next.

**Limitations.** A coordinate landing inside a picture can still point to the wrong ink. This test has not shown that any outline correctly describes a letter, and it has not translated anything.

**Next step.** Compare the fixed location with its outline, preserving any mismatch rather than moving the outline until it fits.

[Protocol](../experiments/E438_FIXED_TRACE_COORDINATE_MAP_PROTOCOL.md), mapped records, independent audit, fixed future view plan.
