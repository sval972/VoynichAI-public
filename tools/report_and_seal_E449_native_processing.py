from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E449_preregistration.json');f=load('data/metadata/E449_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
a=load('results/E449/v1/independent_frame_registration_audit.json');m=load('results/E449/v1/metrics.json');s=load('results/E449/v1/summary.json');assert a['status']=='pass' and not s['candidate_geometry_accepted'];assert m['mutual_ratio_matches']==6 and m['fit_inliers']==3
check_guard('E449_PROCESSED_REFERENCE_REGISTRATION');check_guard('E449_PROCESSED_REFERENCE_AUDIT')
report='reports/E449_NATIVE_DOCUMENTED_PROCESSING_FAILURE_REPORT.md'
Path(report).write_text('''# E449 — Documented processing also fails the fixed native comparison

N1/N3 source/fixture/recipe/replay/scalar checks pass; N2 fails. Six mutual matches give three fit pairs/three inliers in two fit cells and three geometric checks in two check cells. The candidate determinant−18.4252 fails the orientation/plausibility gate; median check error18,993.9working pixels/p95 19,259.3. The fixed mismatch gap16.21pixels fails its20pixel gate. Preserve the finite but unacceptable candidate and all diagnostics; there is no qualified original-image outline map.

Same raw source and target box[2960,2274,5650,4933] as E447. Only declared photometry differs: source ordinary grayscale; target RGB→exact documented recipe/JPEG85 before longest1536 resize. Nineteen scientific fixtures pass. The audit executes the unchanged pinned script on the lossless institutional RGB context, reproduces working pixels exactly, and replays13feature/match/fit arrays. Six residual records, grid/quantile/determinant/mismatch/baseline and global target-offset composition independently checked to1e-10. Shared Pillow/OpenCV implementation remains explicit, no independent physical validation.

Fit arrays bound before check metrics; completed outputs bound before audit. Guarded producer10.96seconds and audit9.04seconds, no physical storage faults. No manual view, source edit, annotation/class/transcription/protected value, model/witness/tokenization change, GPU/Azure/contact/publication/reset. The negative determinant and enormous errors are a false-fit diagnostic, not evidence for a mirrored real manuscript image.

Inference: these two declared photometric attempts do not qualify the processed reference's relation to the original. Additional coordinate provenance, crop/version mismatch and unsupported processing remain possibilities. Neither failed run distinguishes them. Stop this bounded preprocessing branch; do not expand thresholds/parameters until a match appears. E443 decoration and E445 handwriting-vicinity judgments remain unchanged; physical units NOT_READY.

Next: register a bounded whole-reference/context geometry inspection and documentary source-provenance check. Seek an explicit reference/original crop link before fitting further variants. No translation or language assignment follows from this result.

## Plain-language explanation

**Question.** Does the documented picture-processing recipe establish where the reference belongs in the original?

**Approach.** We applied that one recipe to the same fixed area and used unchanged matching checks. The original script independently reproduced the processed pixels.

**Findings.** The map failed badly. A few coincidental matches can create a mathematical map, but it does not predict the other details correctly.

**Limitations.** We still do not know the reference's exact crop, version or processing history. This failure does not prove it is unrelated to the manuscript.

**Next step.** Examine the source-frame provenance and fixed whole-image structure before attempting another matching method.

[Protocol](../experiments/E449_FIXED_PROCESSED_REFERENCE_PROTOCOL.md), [metrics](../results/E449/v1/metrics.json), [audit](../results/E449/v1/independent_frame_registration_audit.json).
''',encoding='utf8')
dump(Path('results/E449/retention_validation.json'),dict(status='pass_retention_native_recipe_fit_refused',candidate_geometry_accepted=False,N1=s['N1'],N2=s['N2'],N3=a['N3'],mutual_matches=6,fit_inliers=3,check_pairs=3,original_outline_location='UNKNOWN',manual_views=0,annotations_transferred=0))
print(dict(sealed=seal('E449',report,'E449 same native context/documented processing refused:19fixtures and exact original-script working pixels pass; six matches/three inliers/huge check errors/negative determinant, no accepted map. Stop preprocessing branch; next source provenance.',['src/imaging/documented_uv_style.py','tests/test_documented_uv_style.py','src/imaging/affine_frame_registration.py','tests/test_affine_frame_registration.py','tests/test_E449_processed_reference_frames.py'],'Complete failed native recipe comparison; no original unit labels or coordinate rescue',bindings)))
