from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E448_preregistration.json');f=load('data/metadata/E448_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
s=load('results/E448/v1/summary.json');a=load('results/E448/v1/independent_registration_audit.json');assert a['status']=='pass' and s['joint_registered_control_readiness'];check_guard('E448_PROCESSED_REGISTRATION');check_guard('E448_PROCESSED_AUDIT')
rows=[load('results/E448/v1/'+n+'/metrics.json') for n in p['cases']]
table='| Case | Matches | Fit inliers | Check pairs | Check p95 (px) | True map max error (px) | Decision |\n|---|---:|---:|---:|---:|---:|---|\n'
for r in rows:table+='| '+' | '.join(str(v) for v in [r['case'],r['mutual_ratio_matches'],r['fit_inliers'],r['check_pairs'],r['check_p95_pixels'],r['true_probe_max_error_pixels'],r['status']])+' |\n'
report='reports/E448_DOCUMENTED_PROCESSING_CONTROLS_REPORT.md'
Path(report).write_text('''# E448 — Documented processing controls pass

K1–K4 pass; both planted partial-image maps accepted within0.068pixel, all three negatives refused. Fourteen fixtures pass. The exact preserved E433 recipe executed separately on all five raw synthetic targets produces byte-identical JPEGs; working target pixels also agree. This qualifies declared software conformance and limited synthetic matching, not E444's processing history or physical UV photography.

'''+table+'''
Raw target, generated target JPEG/pixels, processed/masked/JPEG85 reference and every fitted array remain separate. Fixed background subtraction/normalization/sharpening/floor18/JPEG85 is the one source-backed candidate. Original parameters, known maps, annular missing areas, estimator and gates are frozen. No processing parameter sweep. Fit arrays bound before checks; completed outputs bound before audit.

Audit exactly replays65arrays and independently checks484scalar residuals, grid assignments, quantiles, determinants and known-map probe errors to1e-10. Original script conformance uses the same OpenCV implementation, not an independently implemented filter or physical-image truth. Producer body8.29seconds; run/audit guards10.89/8.97seconds, no physical storage faults. No native values, manual views, protected text, class/gloss features, model update, GPU, Azure, contact, publication or reset.

Inference: ready for one separately registered real processed-reference comparison using this declared target processing. Limits: synthetic texture richness, grayscale-as-RGB fixture sources, relative blur scale, missing-area processing order, lossy compression and unknown native reference history. E447 inversion-only failure is not replaced. A new native refusal must remain limited method failure; no parameter/region tuning to obtain acceptance.

Next: E449 unchanged source/reference and target area, source ordinary grayscale and target documented full-region processing before longest1536 working resize. Freeze this stage and test RGB channel conversion explicitly. If accepted/audited, consider a separate same-ID1 original-image projection; no original units/classes or meanings yet.

## Plain-language explanation

**Question.** Can the documented picture-cleaning recipe help match a partly hidden reference to its source?

**Approach.** We generated known examples and difficult negative examples using the preserved recipe. We also ran the original script separately and compared its files exactly.

**Findings.** Both known locations were recovered closely, all negative examples were rejected, and the generated files matched the original script.

**Limitations.** We do not know whether this recipe created the real reference. A successful picture match still would not identify letters or translate words.

**Next step.** Try this single declared recipe once on the same fixed training image area, retaining either outcome.

[Protocol](../experiments/E448_DOCUMENTED_PROCESSING_CONTROLS_PROTOCOL.md), [summary](../results/E448/v1/summary.json), [audit](../results/E448/v1/independent_registration_audit.json).
''',encoding='utf8')
dump(Path('results/E448/retention_validation.json'),dict(status='pass_source_free_documented_processing_controls',joint_registered_control_readiness=True,array_replays=65,scalar_residuals=484,exact_original_recipe_JPEGs=5,native_values=0,physical_processing_history='UNKNOWN'))
print(dict(sealed=seal('E448',report,'E448 documented processing controls:14fixtures/two known maps within0.068px/three negatives refused/five JPEGs byte-identical to pinned script/65array replays and484scalar checks. Next fixed native recipe trial.',['src/imaging/documented_uv_style.py','tests/test_documented_uv_style.py','src/imaging/affine_frame_registration.py','tests/test_affine_frame_registration.py'],'Source-free documented photometric conformance and limited geometry qualification',bindings)))
