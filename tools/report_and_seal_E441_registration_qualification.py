from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E441_preregistration.json');f=load('data/metadata/E441_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E441/v1/independent_registration_audit.json');s=load('results/E441/v1/summary.json');assert a['status']=='pass' and s['joint_registered_control_readiness'];check_guard('E441_SYNTHETIC_REGISTRATION');check_guard('E441_SYNTHETIC_REGISTRATION_AUDIT')
report='reports/E441_SOURCE_FREE_IMAGE_REGISTRATION_QUALIFICATION_REPORT.md';Path(report).write_text('''# E441 — Fixed image-registration controls pass

K1–K4 pass and joint registered control readiness is true. The fixed affine estimator recovers both known synthetic transformations within 0.057 pixel at the nine registered probes and refuses all three negative controls. No manuscript or known-script image was opened. This qualifies the declared software/geometry procedure for a separately registered TRAIN image comparison, not native image alignment or letter identity.

| Case | Mutual matches | Fit inliers | Geometric check pairs | Check95th-percentile error | Planted-map maximum error | Decision |
|---|---:|---:|---:|---:|---:|---|
| Known affine1 | 1617 | 832 | 785 | 0.291591px | 0.034610px | Accept |
| Known affine2 | 1683 | 856 | 827 | 0.345633px | 0.056019px | Accept |
| Blank | 0 | 0 | 0 | Undefined | Undefined | Refuse |
| Unrelated texture | 4 | 3 | 0 | Undefined | Undefined | Refuse |
| Repeating pattern | 0 | 0 | 0 | Undefined | Undefined | Refuse |

Both positives cover all eight even fit-grid cells and all eight odd geometric-check cells. Check medians are 0.081689/0.101721pixel. The planted targets were generated through independent Pillow inverse warps; exact pixel-edge/center conversion is explicit. The checkerboard partition prevents fitting the check coordinates; these are synthetic geometric partitions, not native validation/test data roles. All matches and failed/undefined metrics are retained.

SIFT detects local image features. Strict two-neighbor distance ratios in both directions plus mutual correspondence restrict the pairs. RANSAC estimates a general affine map from fit pairs only. Fit matrices and arrays were saved and their hashes recorded before check evaluation. Fixed parameters and acceptance gates are in the protocol; no parameter sweep or alternative model was attempted. OpenCV's official [SIFT API](https://docs.opencv.org/4.13.0/d7/d60/classcv_1_1SIFT.html) and [affine estimation API](https://docs.opencv.org/4.13.0/d9/d0c/group__calib3d.html) were checked against the existing4.13.0runtime. This documentary description is below120words per source with no quotations.

Eight scientific fixtures pass, including a deliberately wrong geometric-check mapping that must be refused despite a correct fit subset. A test-file syntax error before registration is preserved with its original source and narrow correction; no endpoint data had been generated. The frozen registered run used the corrected passing fixtures.

The audit exactly replays65feature/match/fit arrays and independently checks3,304scalar residuals, partitions, quantiles, gates and true-map probe errors within1e-10. Feature extraction, matching and RANSAC replay share OpenCV; no independently implemented SIFT claim. Scalar geometry/quantile arithmetic is separate. Runtime native-extension hashes unchanged; no package installation. Completed outputs bound before audit. Producer body6.05seconds; run/audit guards9.03/7.05seconds, no physical storage events. Artifacts about4.41MB.

Observation: these five controls behave as registered. The unrelated pictures still yield a finite positive-determinant affine matrix from three accidental inliers; the broader support and geometric-check gates refuse it. A mathematically valid fitted matrix alone is therefore insufficient evidence for source correspondence. Inference: the fixed estimator is ready for one frozen TRAIN image-pair check. Limitations: limited synthetic coverage, interpolation differences, selected texture richness, general-affine assumption, detector/matcher dependence and absence of any native result. A global fit can fail locally or mistake related images; no geometry score is a language score. A refusal means the bounded method did not qualify the pair, not that no relationship exists.

Next: separately register E442 using only the unchanged viewer and institutional TRAIN sources, deterministic grayscale/longest-side1536 working derivatives and exact pixel-center frame conversion. Freeze the fitted map before geometric checks. No annotation transfer/view unless the native pair passes its fixed gates and independent audit; prior E439 correspondence stays unknown. No protected values, new source transfer, OCR, linguistic features, model update, GPU, Azure, contact, publication or reset.

## Plain-language explanation

**Question.** Can the image-matching method recover a known change in picture geometry and avoid obvious false matches?

**Approach.** We made two transformed copies of synthetic pictures and three difficult negative examples. The method fitted some locations and had to predict other locations it had not fitted.

**Findings.** It recovered both known transformations very closely and refused the blank, unrelated and repeating pictures. A separate calculation and exact replay checked the results.

**Limitations.** These are controlled examples. Real manuscript pictures may differ in ways this method cannot handle, and matching pictures does not identify letters or translate text.

**Next step.** Apply the same frozen settings once to the two training foldout images, then check the geometry before considering a new detailed view.

[Protocol](../experiments/E441_SOURCE_FREE_FRAME_REGISTRATION_PROTOCOL.md), [summary](../results/E441/v1/summary.json), [audit](../results/E441/v1/independent_registration_audit.json), [fixture correction](../logs/E441_pre_registration_fixture_correction.md).
''',encoding='utf8')
# The unrelated control's partition count is checked explicitly rather than assumed from total matches.
row=load('results/E441/v1/negative_unrelated/metrics.json');assert row['fit_inliers']==3 and row['check_pairs']==0
dump(Path('results/E441/retention_validation.json'),dict(status='pass_source_free_controls_only',K1=s['K1'],K2=s['K2'],K3=s['K3'],K4=a['K4'],joint_registered_control_readiness=True,cases=5,array_replays=65,scalar_residuals=3304,native_images_opened=0,native_registration_or_glyph_truth='UNKNOWN'))
extras=['src/imaging/affine_frame_registration.py','tests/test_affine_frame_registration.py','literature/raw/E441_OpenCV_official_API_check.json'];note='E441 source-free frame estimator: 8 fixtures/two known affine positives recovered<=0.057px/three negative controls refused; 65 arrays exactly replay and 3,304 scalar residuals independently agree. No native/knownscript images. Next frozen TRAIN two-image registration, no annotation/glyph truth yet.'
print(dict(sealed=seal('E441',report,note,extras,'Fixed image-registration procedure qualified on limited synthetic controls; native geometric/letter truth untested',bindings)))
