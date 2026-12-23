from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E447_preregistration.json');f=load('data/metadata/E447_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
a=load('results/E447/v1/independent_frame_registration_audit.json');s=load('results/E447/v1/summary.json');m=load('results/E447/v1/metrics.json');assert a['status']=='pass' and not s['candidate_geometry_accepted'];assert m['mutual_ratio_matches']==4 and m['fit_pairs']==1 and m['check_pairs']==3
check_guard('E447_REFERENCE_REGISTRATION');check_guard('E447_REFERENCE_AUDIT')
report='reports/E447_FIXED_REFERENCE_REGISTRATION_FAILURE_REPORT.md'
Path(report).write_text('''# E447 — Fixed reference-to-original match refused

N1 and N3 pass for source/fixture/replay/scalar checks; N2 fails. The declared inversion and unchanged affine estimator give only four mutual feature matches: one fit pair and three geometric-check pairs in one check cell. No fitted matrix exists, no checked map or outline transfer is available. This is a complete negative result for the bounded method, not evidence that the images are unrelated.

Source is the unchanged processed P1 RGB3600×3551 reference; target is the institutional RGB7925×7268 image. The target box[2960,2274,5650,4933],2690×2659, was mechanically fixed from nominal published reference corners, accepted viewer→Yale map and200pixel margin before fitting. Source-only inverse grayscale and longest1536 Lanczos derivatives yield1536×1515 and1536×1518. Detector counts2584/3000, four mutual strict-ratio pairs. All primary gates fail or are undefined; secondary mismatch diagnostics are undefined, not counted as passing. No thresholds/regions were adjusted.

Thirteen fixtures pass. Fitted arrays and completed outputs bound before check evaluation and audit respectively. Audit exactly replays13arrays and four scalar residual records, independently reconstructs working pixels, grid cells, absent-matrix behavior and acceptance decision. Pillow/OpenCV routines shared explicitly; scalar arithmetic separate. Producer/audit guards6.95/6.99seconds with no physical storage events. No manual view, annotation transfer, class/transcription feature, protected value, model update, GPU, Azure, contact, publication or reset.

Inference: inversion alone did not bridge the processed reference and original within this fixed context. Possible contributors include richer image processing, coarse resampling, unknown crop/version or transformations not covered by the model. None is isolated by this run. E443 nominal-placement decoration and E445 direct-reference handwriting judgments remain intact; fine original ink correspondence and physical unit readiness stay UNKNOWN/NOT_READY.

Next: qualify one source-backed background-subtraction pipeline on controlled examples before another native comparison. The existing E433 static recipe provides a concrete processing candidate; it is not proof of how this exact reference was created. No unbounded preprocessing/coordinate sweep.

## Plain-language explanation

**Question.** Can the tested method locate the processed reference in the original manuscript picture?

**Approach.** We fixed the comparison area and settings before running, reversed the reference's brightness and tried to match image details.

**Findings.** It found too few reliable details to establish a map. We kept the result and did not move the outline to make it look right.

**Limitations.** The reference has processing beyond a brightness reversal, and its historical crop/version is uncertain. Failure here does not prove it came from a different picture.

**Next step.** Test a documented processing recipe on known examples, then consider a separately registered native comparison if those controls pass.

[Protocol](../experiments/E447_FIXED_REFERENCE_REGISTRATION_PROTOCOL.md), [metrics](../results/E447/v1/metrics.json), [audit](../results/E447/v1/independent_frame_registration_audit.json).
''',encoding='utf8')
dump(Path('results/E447/retention_validation.json'),dict(status='pass_retention_native_partial_fit_refused',candidate_geometry_accepted=False,N1=s['N1'],N2=s['N2'],N3=a['N3'],mutual_matches=4,fit_pairs=1,check_pairs=3,original_outline_location='UNKNOWN',manual_views=0,annotations_transferred=0))
print(dict(sealed=seal('E447',report,'E447 fixed processed-reference→original match refused:13fixtures/13array replays pass, only4mutual pairs/1fit/3checks/no matrix. No transfer or tuning; next source-backed photometric controls.',['src/imaging/affine_frame_registration.py','tests/test_affine_frame_registration.py','tests/test_E447_reference_frames.py'],'Complete bounded native-image method failure; image relationship/unit truth unresolved',bindings)))
