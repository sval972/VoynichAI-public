from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E453_preregistration.json');f=load('data/metadata/E453_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E453/v1/independent_frame_registration_audit.json');m=load('results/E453/v1/metrics.json');s=load('results/E453/v1/summary.json');assert a['status']=='pass' and not s['candidate_geometry_accepted'];check_guard('E453_NATIVE_ELIGIBLE_REGISTRATION');check_guard('E453_NATIVE_ELIGIBLE_AUDIT')
report='reports/E453_FIXED_NATIVE_ELIGIBILITY_FAILURE_REPORT.md'
Path(report).write_text('''# E453 — Eligible feature selection does not qualify the native map

N1/N3 source/fixture/mask/replay/scalar checks pass; N2 fails. Source1677/target3000eligible keypoints produce five mutual pairs: two fit pairs, no matrix, three checks in one cell. The frozen method cannot transfer the outline to original ink. Preserve this complete limited-method failure; detector competition observed in E451 is not a sufficient explanation or solution.

Same E447 original inputs, target box and working pixels. New E452qualified eligibility-before-cap method uses source erosion4working pixels and target nominal support expanded by the earlier200Yale-pixel margin, no mask/feature/ratio sweep. Four raw/final mask arrays retained and independently reproduced at every pixel through separate scalar-form inverse mapping and integral-image morphology. The masks are broad nominal area priors, not writing/letter labels. Native real-frame geometry remains unknown.

Twenty-three fixtures pass, including512exhaustive three-square masks×erosion/dilation (1024morphology comparisons). Audit exactly replays17bundle arrays, independently filters/sorts/caps eligible candidates and verifies five scalar pair records and absent-matrix/gate behavior. All'''+str(a['mask_audit']['mask_pixels_checked'])+''' mask pixels agree. Source/target eligible pixel totals'''+str(a['mask_audit']['source_eligible_pixels'])+'/'+str(a['mask_audit']['target_eligible_pixels'])+'''. Shared OpenCV feature/descriptor/matching/fit replay and Pillow decoding explicit; independent morphology uses prefix sums instead of OpenCV. Fit arrays/completed outputs bound before checks/audit. Producer/audit guards8.91/7.03seconds, no physical storage faults.

Inference: this capped-detector/mask branch is insufficient for the current processed-reference/original pair. Nominal coordinate/processing/version mismatch, coarse reference pixels and cross-image appearance remain alternatives not isolated here. Stop this bounded branch; do not enlarge detector/mask parameters until acceptance appears. E443 original nominal decoration placement and E445 raw-reference writing-vicinity evidence remain unchanged. No manual view/annotation transfer, protected/class/transcription values, original source/corpus/model changes, GPU/Azure/network/contact/publication/reset.

Next: separately check the exact whole-page processed asset documented in the preserved viewer HTML. A linked whole-page reference may resolve crop provenance through a different explicit source route. Its filename cannot prove physical UV or common coordinates; images must still be checked. No accepted physical units or translation.

## Plain-language explanation

**Question.** Does prioritizing the writing area allow us to locate the reference in the original?

**Approach.** We used the controlled feature-selection method once, with masks fixed beforehand. A separate calculation checked every mask pixel and all matching calculations.

**Findings.** The checks were correct, but the images still produced too few reliable matches to establish a map.

**Limitations.** Prioritizing an area cannot resolve an unknown crop/version or large appearance differences. This failure does not prove the reference is unrelated.

**Next step.** Investigate the documented whole-page reference asset and its provenance rather than keep adjusting this method.

[Protocol](../experiments/E453_FIXED_NATIVE_ELIGIBILITY_PROTOCOL.md), [metrics](../results/E453/v1/metrics.json), [audit](../results/E453/v1/independent_frame_registration_audit.json).
''',encoding='utf8')
dump(Path('results/E453/retention_validation.json'),dict(status='pass_retention_native_eligible_fit_refused',candidate_geometry_accepted=False,N1=s['N1'],N2=s['N2'],N3=a['N3'],mask_pixels_checked=a['mask_audit']['mask_pixels_checked'],mutual_matches=5,fit_pairs=2,check_pairs=3,manual_views=0,annotations_transferred=0,physical_units='NOT_READY'))
print(dict(sealed=seal('E453',report,'E453 fixed native eligible trial refused:23fixtures/17array replays/all mask pixels independently pass, only5pairs/2fit/no matrix. Stop detector-adjustment branch; next documented whole-page processed source.',['src/imaging/eligible_affine_registration.py','tests/test_eligible_affine_registration.py','src/imaging/feature_support_coverage.py','src/imaging/affine_frame_registration.py','tests/test_affine_frame_registration.py','tests/test_E453_working_eligibility.py','tests/test_E453_mask_audit.py'],'Complete bounded native eligibility failure; no original glyph map or parameter rescue',bindings)))
