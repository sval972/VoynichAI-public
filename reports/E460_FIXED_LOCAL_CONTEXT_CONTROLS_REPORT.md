# E460 — Fixed local-context controls pass

All six positive contexts support the true pose; all ten blank/unrelated/wrong/rotation/periodic contexts refuse it. Twelve fixtures pass. Source-only32-square patch selection uses the unchanged16-pixel global grid, >=512eligible pixels, complete ROI containment and all cell parities. At least2patches, >=90%defined on both poses, median correlation>=0.60 and median paired candidate-minus-shift64 gap>=0.30 are fixed requirements. All patches and undefined records remain; fewer than2would be UNKNOWN, not evidence of absence. Correlation is not confidence or translation.

| Case | Patches | Candidate score | Paired gap | Decision |
|---|---:|---:|---:|---|
| positive_exact_context0 | 20 | 0.9823334239196834 | 0.9611936161245442 | SUPPORTED_LOCAL_IMAGE_AGREEMENT |
| positive_exact_context1 | 20 | 0.9871092622467761 | 1.0583029061885503 | SUPPORTED_LOCAL_IMAGE_AGREEMENT |
| positive_warped_context0 | 20 | 0.9606539995351921 | 0.871006496486326 | SUPPORTED_LOCAL_IMAGE_AGREEMENT |
| positive_warped_context1 | 20 | 0.9853280809662677 | 0.9973890377207001 | SUPPORTED_LOCAL_IMAGE_AGREEMENT |
| positive_coarse_context0 | 20 | 0.8828800771267525 | 0.8679779476394391 | SUPPORTED_LOCAL_IMAGE_AGREEMENT |
| positive_coarse_context1 | 20 | 0.8960890799147221 | 0.9772570067702375 | SUPPORTED_LOCAL_IMAGE_AGREEMENT |
| negative_blank_context0 | 20 | -1.0 | 0.0 | REFUSE_LOCAL_IMAGE_AGREEMENT |
| negative_blank_context1 | 20 | -1.0 | 0.0 | REFUSE_LOCAL_IMAGE_AGREEMENT |
| negative_unrelated_context0 | 20 | -0.04296610315621006 | -0.013662106557669803 | REFUSE_LOCAL_IMAGE_AGREEMENT |
| negative_unrelated_context1 | 20 | -0.008811414752301055 | 0.061556847322657635 | REFUSE_LOCAL_IMAGE_AGREEMENT |
| negative_wrong_pose_context0 | 20 | -0.020790526452248284 | -0.01702445839657969 | REFUSE_LOCAL_IMAGE_AGREEMENT |
| negative_wrong_pose_context1 | 20 | -0.0019929996428640186 | -0.01528344708412198 | REFUSE_LOCAL_IMAGE_AGREEMENT |
| negative_rotation180_context0 | 20 | -0.04788096619211055 | -0.06169534007907934 | REFUSE_LOCAL_IMAGE_AGREEMENT |
| negative_rotation180_context1 | 20 | 0.061323011297630195 | 0.08566954526659745 | REFUSE_LOCAL_IMAGE_AGREEMENT |
| negative_periodic_ambiguity_context0 | 20 | 0.9968665602614302 | 0.0 | REFUSE_LOCAL_IMAGE_AGREEMENT |
| negative_periodic_ambiguity_context1 | 20 | 0.9969760960866424 | 0.0 | REFUSE_LOCAL_IMAGE_AGREEMENT |

Independent scalar selection, bilinear sampling, centered correlations, medians and decisions reproduce 655360samples and 640correlations; maximum sample discrepancy 8.22808488010196e-12, below1e-10. Decoder/control worlds are shared, and overlapping patches dependent. The control variants reuse earlier E457 worlds/results; no independent empirical sample or historical handwriting validity claim.

Producer ran cleanly on2026-10-09 before the session interruption. Completed outputs were bound on2026-10-12 before this separate audit; the multi-day completion-to-binding delay is explicit. Registration preceded producer, code/source bindings unchanged and independent audit agrees, but the outputs were not sealed at original completion. No native/control threshold tuning, native/protected/class/transcription values or manual views introduced. Producer/audit physical guards3.02/7.24seconds, no storage events. No GPU/Azure/contact/publication/reset.

Inference: limited control qualification permits one separately registered TRAIN diagnosis of all19existing trace contexts. A supported local processed-image correspondence does not establish original ink boundaries, atomic units or linguistic values. Native source reuse/fit history must remain explicit; no odd-cell held-out claim in this local method.

## Plain-language explanation

**Question.** Can the picture-match check work in small regions and reject misleading locations?

**Approach.** We fixed two small regions in controlled images, compared correct and deliberately shifted locations, and included blank and repeating patterns.

**Findings.** All six correct-region examples passed. All ten negative or ambiguous examples were refused. A separate calculation confirmed every result.

**Limitations.** These are controlled examples and reuse earlier images. A local match locates writing; it does not read or classify it.

**Next step.** Apply the same rules to all19registered manuscript trace contexts, keeping every weak or inconclusive result.

[Protocol](../experiments/E460_FIXED_LOCAL_CONTEXT_CONTROLS_PROTOCOL.md), [summary](../results/E460/v1/summary.json), audit.
