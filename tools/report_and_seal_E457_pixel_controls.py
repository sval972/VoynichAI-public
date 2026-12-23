from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E457_preregistration.json');f=load('data/metadata/E457_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E457/v1/summary.json');a=load('results/E457/v1/independent_pixel_control_audit.json');assert a['status']=='pass' and s['joint_registered_control_readiness'];check_guard('E457_PIXEL_CONTROLS');check_guard('E457_PIXEL_AUDIT')
table='| Case | Candidate cell score | Paired cell gap | Decision |\n|---|---:|---:|---|\n'
for name in p['cases']:
    r=load('results/E457/v1/'+name+'/metrics.json');table+='| '+' | '.join(str(v) for v in [name,r['poses']['candidate']['median_cell_score'],r['median_paired_cell_gap'],r['status']])+' |\n'
report='reports/E457_SOURCE_FREE_PIXEL_AGREEMENT_CONTROLS_REPORT.md'
Path(report).write_text('''# E457 — Pixel evidence controls accept true maps and refuse ambiguity

K1–K4 pass. Three known maps accepted; five blank/unrelated/wrong/ambiguous controls refused. Every case has128fixed32-square source patches in6odd cells. Correlations are image-similarity measures, not confidence probabilities or linguistic evidence.

'''+table+'''
Repeating-pattern candidate score0.996922 would look persuasive in isolation; its alternative location is equally good, paired gap0, so the fixed method refuses unique-position evidence. Blank score−1is an undefined-patch sentinel, not measured anticorrelation. Positive coarse-reference score0.889966still passes the registered0.60score/0.30gap gates. No thresholds/poses/patches changed after values.

Patches lie wholly in odd geometric cells; eligibility fixed from source only, >=512of1024pixels. Brightness-normalized Pearson sampling uses all eligible pixels, with bilinear target lookup. Missing pixels or zero variance become undefined score−1; all patches remain. Cell medians handle uneven counts but overlapping patches remain dependent; no significance, independent-sample or probability claims. Shared worlds are controlled variants, not independent empirical samples.

Eight fixtures pass including12,800exhaustive binary bilinear checks. Completed outputs bound before audit. Separate scalar sampling/centered-sum correlations/selection/group medians/gates reproduce2,097,152samples and2,048patch correlations, maximum discrepancy9.47e-12<=1e-10. Synthetic generator/Pillow decoder shared; scalar sampler/correlation/statistics separate. Producer body3.58seconds/run guard7.21seconds/audit15.01seconds, no physical storage events. No native values/views, protected/class/transcription features, GPU/Azure/network/contact/publication/reset.

Inference: software and declared limited controls qualify one separately registered native pixel check. Limits: synthetic background subtraction/photometric changes, small world set, fixed alternate pose, overlapping patches and uncalibrated native processing/version. Native fit history/source reuse must be disclosed; passing new pixel evidence does not retroactively pass E456keypoint gates or certify original ink boundaries.

Next E458: unchanged E456TRAIN working pixels/support and frozen low-support pose, fixed+64target-pixel alternative, published nominal map as secondary comparison. Keep all cell scores/undefined records; no new fitting, pose/mask search, protected evaluation or original-outline transfer in the check.

## Plain-language explanation

**Question.** Can a picture-similarity check reject convincing but ambiguous matches?

**Approach.** We tested known locations, degraded references, wrong locations and repeating pictures. A match had to beat a fixed alternative, not just score highly.

**Findings.** All three known maps passed and all five negative or ambiguous examples were refused. A repeating image scored almost perfectly but was refused because another location was equally good.

**Limitations.** The tests are controlled examples. Real processing differences may still defeat the method, and similarity scores do not identify letters or translate words.

**Next step.** Test the frozen manuscript candidate using these unchanged rules, retaining either outcome.

[Protocol](../experiments/E457_SOURCE_FREE_PIXEL_AGREEMENT_PROTOCOL.md), [summary](../results/E457/v1/summary.json), [audit](../results/E457/v1/independent_pixel_control_audit.json).
''',encoding='utf8')
dump(Path('results/E457/retention_validation.json'),dict(status='pass_source_free_pixel_controls',joint_registered_control_readiness=True,cases=8,positive_cases=3,negative_or_ambiguous_cases=5,scalar_samples=2097152,scalar_correlations=2048,native_values_or_views=0))
print(dict(sealed=seal('E457',report,'E457 pixel agreement controls pass:8fixtures/three true maps accepted/five negatives or ambiguity refused; periodic score0.997gap0refused,2097152samples/2048correlations independently agree. Next fixed native pixel check, E456refusal unchanged.',['src/imaging/image_patch_agreement.py','tests/test_image_patch_agreement.py'],'Limited source-free pixel evidence qualification with explicit repeating-pattern ambiguity',bindings)))
