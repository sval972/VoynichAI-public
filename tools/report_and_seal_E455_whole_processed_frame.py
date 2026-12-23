from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E455_preregistration.json');f=load('data/metadata/E455_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
a=load('results/E455/v1/independent_frame_registration_audit.json');s=load('results/E455/v1/summary.json');m=load('results/E455/v1/metrics.json');identity=load('results/E455/v1/identity_diagnostic.json');assert a['status']=='pass' and s['candidate_geometry_accepted'];assert identity['N4']=='PASS_IDENTITY_WITHIN2PIXELS';check_guard('E455_WHOLE_PROCESSED_FRAME');check_guard('E455_WHOLE_PROCESSED_FRAME_AUDIT')
with np.load('results/E455/v1/fitted_candidate.npz',allow_pickle=False) as b:ci=b['check_indices'].copy()
res=np.load('results/E455/v1/all_pair_residuals.npy',allow_pickle=False);outliers=ci[res[ci]>5]
dump(Path('results/E455/v1/exploratory_retained_check_outliers.json'),dict(status='post_evaluation_descriptive_diagnostic',threshold_pixels=5,not_new_acceptance_gate=True,outlier_pair_indices=outliers.tolist(),outlier_errors=res[outliers].tolist(),check_pairs=len(ci),all_checks_retained=True))
report='reports/E455_WHOLE_PROCESSED_IMAGE_FRAME_REPORT.md'
Path(report).write_text('''# E455 — Whole-page processed candidate and viewer share a tightly checked frame

N1–N4 pass. The frozen full-image fit accepts1741mutual matches,838fit inliers and902geometric checks spanning all8fit/all8check cells. Median check error0.064315/p95 0.252169working pixels; fixed cyclic mismatch median601.639928/gap601.575613passes. The fitted original-frame map moves the nine identity probes by at most0.013411viewerpixel, independently passing the2pixel identity prediction. This supports a shared current image frame, not tracing-date history or glyph/meaning truth.

SameRGB2412×2375source/target; inverse source grayscale and ordinary target grayscale, both working1536×1512. Standard qualified estimator/settings/gates unchanged, no masked detector or parameter sweep. The fitted matrix is retained full precision; do not silently replace it with identity even though identity is close. Dimension-only baseline median0.065533/p95 0.248697, also close, consistent with these specifically checked frames rather than equal dimensions alone.

Important limit: maximum geometric-check residual951.826097working pixels. All checks remain included; median/p95 acceptance permits a small fraction of bad correspondences. A post-evaluation descriptive count finds'''+str(len(outliers))+'''check pairs above5pixels, retained in an explicitly exploratory artifact with indices/errors. This threshold did not change any gate or fitted map. Global acceptance does not certify every feature pair or calibrate a local uncertainty bound. Later fixed outline work still needs nearby checks.

Thirteen scientific fixtures pass; fit arrays bound before metrics/completed outputs before audit. Audit exactly replays13arrays and independently checks1741scalar pair residuals, grid/mismatch/baseline statistics, original frame composition and identity probe error<=1e-10. Pillow/OpenCV detector/matching/fit shared, scalar checks separate. Producer/audit guards6.95/5.01seconds, no physical storage faults. No manual view, tracing transfer, protected/class/transcription values, source/corpus/model edits, GPU/Azure/network/contact/publication/reset.

Inference: this explicit whole-page source provides a checked link to the original viewer and, through E442, the institutional frame. The unresolved step is the P1processed crop→whole-page source. Its dimensions/color/pixels and date/processing remain unbound. E443/E445 and failed native crop fits remain unchanged. Next separately register same-reference geometry against a mechanically corresponding processed whole-page context with frozen eligibility and ordinary grayscale polarity, retaining acceptance or refusal without region/threshold sweep.

## Plain-language explanation

**Question.** Does the processed whole-page picture use the same locations as the ordinary viewer picture?

**Approach.** We matched the two fixed pictures and checked many details not used to fit the map. We separately tested whether the map is essentially unchanged coordinates.

**Findings.** The overall alignment is very close to identical. A bad feature match remains in the results, so the map does not certify every detail.

**Limitations.** This links two current whole-page files. It does not establish where the cropped tracing reference belongs, identify letters or translate anything.

**Next step.** Compare that crop with this now-linked processed whole-page source under a separate fixed experiment.

[Protocol](../experiments/E455_FIXED_WHOLE_PROCESSED_FRAME_PROTOCOL.md), [metrics](../results/E455/v1/metrics.json), [map](../results/E455/v1/original_frame_candidate.json), [audit](../results/E455/v1/independent_frame_registration_audit.json), [retained outliers](../results/E455/v1/exploratory_retained_check_outliers.json).
''',encoding='utf8')
dump(Path('results/E455/retention_validation.json'),dict(status='pass_current_whole_image_frame_relation',candidate_geometry_accepted=True,N4=identity['N4'],check_pairs=902,check_median=m['check_median_pixels'],check_p95=m['check_p95_pixels'],check_max=m['check_max_pixels'],check_pairs_above5=len(outliers),identity_probe_max=identity['maximum_identity_displacement_pixels'],manual_views=0,annotations_transferred=0,physical_units='UNKNOWN'))
print(dict(sealed=seal('E455',report,'E455 whole-page processed→viewer fit passes:13fixtures/1741matches/838inliers/902checks median0.0643px, identity nine-probe max0.0134viewerpx. Large check outliers retained; no units/transfer. Next fixed processed-crop provenance link.',['src/imaging/affine_frame_registration.py','tests/test_affine_frame_registration.py','tests/test_E447_reference_frames.py'],'Checked current full-image frame relation with retained outliers; dated crop/unit provenance unresolved',bindings)))
