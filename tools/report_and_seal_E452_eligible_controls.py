from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E452_preregistration.json');f=load('data/metadata/E452_completed_outputs_binding_v1.json');fix=load('data/metadata/E452_audit_correction_v2.json');bindings={**p['bindings'],**f['bindings'],**fix['bindings']};verify_bindings(bindings)
s=load('results/E452/v1/summary.json');a=load('results/E452/v1/independent_registration_audit.json');assert a['status']=='pass' and s['joint_registered_control_readiness'];check_guard('E452_ELIGIBLE_REGISTRATION');check_guard('E452_ELIGIBLE_AUDIT_V2')
failed=load('logs/storage_resume_2026_10_03/E452_ELIGIBLE_AUDIT_guard.json');assert failed['worker_returncode']==1 and not failed['storage_events'] and not failed['stop_reason']
rows=[load('results/E452/v1/'+n+'/metrics.json') for n in p['cases']];table='| Case | Matches | Fit inliers | Checks | Check p95 px | True-map max px | Decision |\n|---|---:|---:|---:|---:|---:|---|\n'
for r in rows:table+='| '+' | '.join(str(v) for v in [r['case'],r['mutual_ratio_matches'],r['fit_inliers'],r['check_pairs'],r['check_p95_pixels'],r['true_probe_max_error_pixels'],r['status']])+' |\n'
report='reports/E452_ELIGIBILITY_BEFORE_CAP_CONTROLS_REPORT.md'
Path(report).write_text('''# E452 — Eligibility-before-cap controls pass

K1–K4 pass after a separately frozen narrow auditor correction. Both known maps accepted within0.050pixel and all three negatives refused, despite deliberately offset target eligibility areas. No native values or views. This qualifies the declared feature-selection procedure on limited controls, not original-image unit truth.

'''+table+'''
The [tagged OpenCV implementation](https://raw.githubusercontent.com/opencv/opencv/4.13.0/modules/features2d/src/sift.dispatch.cpp) applies feature limiting before its pixel-mask filter. We detect without that limit, filter eligible positions, sort response with deterministic ties, cap3000 eligible candidates, then compute descriptors. Other feature thresholds, matching and fit/check acceptance remain unchanged. Web representation preserved, no acquired-source-byte/runtime-source equivalence claim. Source support erosion4px; target support uses known map shifted(+12,−14), expanded38px. Masks select features without changing image pixels.

Fifteen fixtures pass. Fit candidates bound before checks and completed outputs before audit. Exact replay of'''+str(a['array_replays'])+''' arrays plus independent candidate filtering/sorting/cap and'''+str(a['scalar_residual_comparisons'])+''' residual calculations, grids/quantiles/determinants/probe errors<=1e-10. Shared OpenCV detector/descriptor/fit and mask generation explicit; scalar selection/geometry separate. Initial auditor stopped because its inner candidate-record loop shadowed the metrics dictionary. Original code/log/failure retained; V2 only renames the variable, frozen before rerun. Producer/criteria/results unchanged. Guards6.95seconds producer,2.92seconds failed audit,7.01seconds corrected audit; no physical storage events.

Inference: ready for one separately frozen native eligibility trial. Limited synthetic textures, known approximate area priors, descriptor competition and unknown native reference map remain constraints. A mask may omit true matches; native refusal stays a bounded result, not no relationship. No protected/class/transcription features, source or model/witness/tokenization change, GPU/Azure/contact/publication/reset.

Next: E453 same E447 working pixels; source original black-exclusion support nearest-mapped/eroded4working pixels. Target support derives from the frozen nominal reference→Yale map and expands the pre-existing200Yale-pixel margin after working conversion. Freeze geometry/masks before matching and audit all mask pixels independently; no new region/threshold sweep. If accepted/audited, separately inspect sameID1 through the checked map.

## Plain-language explanation

**Question.** Can we prioritize comparable picture details without trusting an exact initial location?

**Approach.** We selected eligible details before limiting their number and tested known pictures with deliberately imperfect area masks, plus negative examples.

**Findings.** Both known locations were recovered closely; blank, unrelated and repeating examples were rejected. A corrected audit confirmed selection order and calculations.

**Limitations.** The real reference's location is still uncertain. These controls do not identify letters or prove the real images will match.

**Next step.** Apply the fixed selection method once to the existing real images, with masks and acceptance checks recorded beforehand.

[Protocol](../experiments/E452_ELIGIBILITY_BEFORE_CAP_CONTROLS_PROTOCOL.md), [audit](../results/E452/v1/independent_registration_audit.json), [preserved audit correction](../logs/E452_audit_variable_shadow_correction.md).
''',encoding='utf8')
dump(Path('results/E452/retention_validation.json'),dict(status='pass_source_free_eligible_controls_with_preserved_auditor_correction',joint_registered_control_readiness=True,array_replays=a['array_replays'],scalar_residuals=a['scalar_residual_comparisons'],original_auditor_failure_preserved=True,physical_unit_truth='UNKNOWN'))
print(dict(sealed=seal('E452',report,'E452 eligibility-before-cap controls:15fixtures/two known maps within0.050px/three negatives refused; independent selection/replay/scalars pass after preserved variable-shadow audit correction. Next one frozen native eligible trial.',['src/imaging/eligible_affine_registration.py','tests/test_eligible_affine_registration.py','src/imaging/affine_frame_registration.py','tests/test_affine_frame_registration.py','literature/raw/E452_OpenCV_mask_order_web_check.json'],'Limited source-free eligibility selection qualification with retained auditor failure',bindings)))
