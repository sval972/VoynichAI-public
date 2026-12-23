from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E442_preregistration.json');f=load('data/metadata/E442_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E442/v1/independent_frame_registration_audit.json');s=load('results/E442/v1/summary.json');m=load('results/E442/v1/metrics.json');assert a['status']=='pass' and s['candidate_geometry_accepted'];check_guard('E442_TRAIN_IMAGE_REGISTRATION');check_guard('E442_TRAIN_IMAGE_REGISTRATION_AUDIT')
report='reports/E442_FROZEN_TRAIN_IMAGE_FRAME_REGISTRATION_REPORT.md';Path(report).write_text('''# E442 — Viewer and institutional images have a closely checked frame relation

N1–N3 pass. The frozen estimator accepts this TRAIN image pair: 697 geometric-check correspondences have median0.046311working pixel and95th-percentile0.188759pixel error. Fixed cyclic mismatching gives median514.736494pixels; paired median gap514.690183pixels exceeds the registered20pixel requirement. This is strong geometric evidence linking the two specific image files, not proof of physical glyph boundaries or a decipherment.

Original viewer2412×2375 and institutional7925×7268 RGB files remain unchanged. Deterministic grayscale/Lanczos working derivatives are1536×1512 and1536×1408. All12fixtures pass. The same source-free-qualified estimator settings return3000source and3001target keypoints (3000 is the configured feature parameter, not asserted as a strict output bound),1361mutual strict-ratio correspondences,664fit pairs and662fit inliers. Fit inliers cover all8even source-grid cells;697check pairs cover all8odd cells. No check pair was discarded to improve scores; maximum check residual0.594700pixel.

The original-coordinate fitted relation is approximately:

`Yale_x = 2.935193094 * viewer_x - 0.000006354 * viewer_y + 726.070906090`

`Yale_y = 0.000021037 * viewer_x + 2.935362422 * viewer_y + 165.462047009`

These are estimates for this pair with pixel-center conventions, not exact physical transformations. The preserved full-precision matrix is authoritative. Inference: the viewer file is geometrically consistent with a cropped/scaled region of the institutional image. This does not prove the processing history, dated annotation-image identity, original camera file or absence of local distortions.

The fixed dimension-only baseline gives check median59.343567/p95 115.574295working pixels. Thus matching sizes/proportions alone would locate details poorly; the checked offsets and scale matter. The paired median/p95 convert to roughly0.24/0.97institutional pixels using the target working scale, but these descriptive residuals are not calibrated local uncertainty bounds. Later glyph work needs checks near its fixed location and preserved coordinate uncertainty.

The fit matrix/pair arrays and hash receipt were saved before geometric-check and secondary evaluation. Completed outputs bound before audit. The audit independently regenerates working pixels, exactly replays13feature/match/fit arrays, and checks1,361scalar paired residuals, all mismatch/baseline residuals, grid assignments, quantiles, gates and original-frame composition within1e-10. Pillow kernels/OpenCV feature extraction and fit replay are shared; independent scalar geometry does not independently implement the feature detector or provide blind physical annotation.

Producer body5.02seconds; run/audit guards6.95/6.99seconds, no physical storage events. Outputs about4.15MB. No manual image views, annotation/crop transfer, transcription/class/semantic value, protected native/known-script research value, witness/tokenization change, model update, source transfer, GPU, Azure, contact, publication or reset. E439's original unknown trace correspondence remains unchanged.

Next: separately register transfer of the same fixed ID1 context/outline through this frozen map, report nearby geometric-check residuals without fitting them, and inspect at most two higher-resolution displays. A clearer source may settle whether the candidate follows handwriting; even a positional match would not establish its sound, meaning or alphabet identity.

## Plain-language explanation

**Question.** How does the viewer's small picture relate to Yale's larger picture?

**Approach.** We used the already tested matching method once, fitted some picture details and checked many other details. We also deliberately mismatched the details as a control.

**Findings.** The pictures align very closely when we account for scale and cropping offsets. Simply resizing by their dimensions would be inaccurate. We now have a checked way to locate the same area in the more detailed image.

**Limitations.** Matching two pictures does not prove that a published outline marks a real letter. The result concerns these specific files, and nearby accuracy still needs checking before a detailed inspection. Nothing has been translated.

**Next step.** Inspect the same previously selected mark at higher resolution, without changing its outline or choosing a more convenient example.

[Protocol](../experiments/E442_FROZEN_TRAIN_IMAGE_REGISTRATION_PROTOCOL.md), [metrics](../results/E442/v1/metrics.json), [full-precision map](../results/E442/v1/original_frame_candidate.json), [independent audit](../results/E442/v1/independent_frame_registration_audit.json).
''',encoding='utf8')
dump(Path('results/E442/retention_validation.json'),dict(status='pass_candidate_image_frame_relation',N1=s['N1'],N2=s['N2'],N3=a['N3'],candidate_geometry_accepted=True,mutual_matches=m['mutual_ratio_matches'],fit_inliers=m['fit_inliers'],check_pairs=m['check_pairs'],check_median=m['check_median_pixels'],check_p95=m['check_p95_pixels'],mismatch_median_gap=m['comparison']['paired_median_gap_pixels'],manual_views=0,annotations_transferred=0,physical_units_language_scan_history='UNKNOWN'))
extras=['src/imaging/affine_frame_registration.py','tests/test_affine_frame_registration.py','tests/test_E442_image_frames.py'];note='E442 frozen TRAIN viewer→Yale image fit passes: 12fixtures/1361mutual matches/662fit inliers/697geometric checks, median0.0463px/p95 0.1888px vs514.7px mismatch gap. 13arrays/scalar maps and raw/working pixels audited; no views or annotation transfer. Next same fixed ID1 higher-resolution context with local residual diagnostics; no glyph/translation truth.'
print(dict(sealed=seal('E442',report,note,extras,'Checked candidate native TRAIN image-to-image frame relation; physical letter/annotation meaning not qualified',bindings)))
