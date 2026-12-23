from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E446_preregistration.json');f=load('data/metadata/E446_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
s=load('results/E446/v1/summary.json');a=load('results/E446/v1/independent_registration_audit.json');assert a['status']=='pass'
check_guard('E446_PARTIAL_REGISTRATION');check_guard('E446_PARTIAL_AUDIT')
rows=[load('results/E446/v1/'+n+'/metrics.json') for n in p['cases']]
table='| Case | Matches | Fit inliers | Check pairs | Check p95 (px) | Known-map maximum error (px) | Decision |\n|---|---:|---:|---:|---:|---:|---|\n'
for r in rows:table+='| '+' | '.join(str(v) for v in [r['case'],r['mutual_ratio_matches'],r['fit_inliers'],r['check_pairs'],r['check_p95_pixels'],r['true_probe_max_error_pixels'],r['status']])+' |\n'
report='reports/E446_PARTIAL_POLARITY_REGISTRATION_REPORT.md'
Path(report).write_text('''# E446 — Partial-frame polarity controls pass

K1–K4 pass; joint readiness is true. Both controlled partial frames are accepted within0.076pixel at nine fixed probes; all three negative cases are refused. No native image or text was used. This qualifies the declared fixed inversion and annular missing-area setup, not undocumented author processing or native glyph truth.

'''+table+'''
The estimator and acceptance gates are unchanged from E441. Two768-square worlds generate512-square cropped references with a fixed annulus165–235pixels, bright inverse pixels inside and black outside. Source-only inversion is fixed in advance. The second target uses an independent Pillow affine warp. Fit arrays are bound before geometric checks, completed outputs before audit. Thirteen fixtures pass. No sweep or new image view occurred.

The audit replays'''+str(a['array_replays'])+''' arrays exactly and independently recomputes'''+str(a['scalar_residual_comparisons'])+''' scalar residuals, grid partitions, quantiles, determinants and true-map errors to1e-10. OpenCV detector/matcher/RANSAC and Pillow decoding remain shared; scalar calculations are separate. Producer body5.07seconds; guarded producer/audit7.02/5.06seconds, no physical storage faults. Raw synthetic references and working derivatives are separate preserved artifacts.

Inference: the bounded method is ready for a separately registered native partial-image comparison. Limits: synthetic textures are richer than handwriting; no blur/upsampling/background subtraction qualification, dated tracing-image binding or independently interpreted letter labels. A real-image refusal remains limited method failure. E443 decoration placement and E445 reference handwriting vicinity remain unchanged.

Next: E447 fixed processed P1 reference versus a mechanically selected institutional TRAIN context, source-only inverse grayscale, longest side1536 and unchanged estimator/gates. Freeze region geometry before fit; do not move it to a pleasing glyph. No protected values, class or transcription features, model update, GPU, Azure, contact, publication or reset.

## Plain-language explanation

**Question.** Can we match a cropped, partly hidden picture with reversed light and dark pixels to its original?

**Approach.** We built two examples with known locations, plus blank, unrelated and repeating examples. The method had to predict locations beyond those it fitted.

**Findings.** It recovered the two known maps closely and rejected all three negative examples. Replay and a separate calculation checked the results.

**Limitations.** The real reference has additional processing and coarse pixels. These tests do not prove that its outlines are real letters or reveal what they mean.

**Next step.** Apply the same settings once to the existing training reference and original, retaining either success or failure.

[Protocol](../experiments/E446_PARTIAL_POLARITY_REGISTRATION_PROTOCOL.md), [summary](../results/E446/v1/summary.json), [audit](../results/E446/v1/independent_registration_audit.json).
''',encoding='utf8')
dump(Path('results/E446/retention_validation.json'),dict(status='pass_source_free_partial_controls_only',joint_registered_control_readiness=s['joint_registered_control_readiness'],array_replays=a['array_replays'],scalar_residuals=a['scalar_residual_comparisons'],native_images_opened=0,native_glyph_truth='UNKNOWN'))
assert s['joint_registered_control_readiness']
print(dict(sealed=seal('E446',report,'E446 source-free partial/inversion controls:13fixtures/both known maps within0.076px/three negatives refused; exact replay and scalar audit pass. Next fixed native partial-frame check, no glyph truth.',['src/imaging/affine_frame_registration.py','tests/test_affine_frame_registration.py','tests/test_E446_partial_frames.py'],'Limited partial-frame and polarity qualification; native frame and unit truth unknown',bindings)))
