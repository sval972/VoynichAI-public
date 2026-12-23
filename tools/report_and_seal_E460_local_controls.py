from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E460_preregistration.json');f=load('data/metadata/E460_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E460/v1/summary.json');a=load('results/E460/v1/independent_local_audit.json');assert a['status']=='pass' and s['joint_registered_control_readiness'];check_guard('E460_LOCAL_CONTROLS');check_guard('E460_LOCAL_AUDIT')
report='reports/E460_FIXED_LOCAL_CONTEXT_CONTROLS_REPORT.md';table='| Case | Patches | Candidate score | Paired gap | Decision |\n|---|---:|---:|---:|---|\n'
for r in s['rows']:table+='| '+' | '.join(str(r[k]) for k in ['case','patches','candidate_score','paired_gap','status'])+' |\n'
Path(report).write_text('''# E460 — Fixed local-context controls pass

All six positive contexts support the true pose; all ten blank/unrelated/wrong/rotation/periodic contexts refuse it. Twelve fixtures pass. Source-only32-square patch selection uses the unchanged16-pixel global grid, >=512eligible pixels, complete ROI containment and all cell parities. At least2patches, >=90%defined on both poses, median correlation>=0.60 and median paired candidate-minus-shift64 gap>=0.30 are fixed requirements. All patches and undefined records remain; fewer than2would be UNKNOWN, not evidence of absence. Correlation is not confidence or translation.

'''+table+f'''
Independent scalar selection, bilinear sampling, centered correlations, medians and decisions reproduce {a['scalar_samples']}samples and {a['scalar_correlations']}correlations; maximum sample discrepancy {a['max_sample_discrepancy']}, below1e-10. Decoder/control worlds are shared, and overlapping patches dependent. The control variants reuse earlier E457 worlds/results; no independent empirical sample or historical handwriting validity claim.

Producer ran cleanly on2026-10-09 before the session interruption. Completed outputs were bound on2026-10-12 before this separate audit; the multi-day completion-to-binding delay is explicit. Registration preceded producer, code/source bindings unchanged and independent audit agrees, but the outputs were not sealed at original completion. No native/control threshold tuning, native/protected/class/transcription values or manual views introduced. Producer/audit physical guards3.02/7.24seconds, no storage events. No GPU/Azure/contact/publication/reset.

Inference: limited control qualification permits one separately registered TRAIN diagnosis of all19existing trace contexts. A supported local processed-image correspondence does not establish original ink boundaries, atomic units or linguistic values. Native source reuse/fit history must remain explicit; no odd-cell held-out claim in this local method.

## Plain-language explanation

**Question.** Can the picture-match check work in small regions and reject misleading locations?

**Approach.** We fixed two small regions in controlled images, compared correct and deliberately shifted locations, and included blank and repeating patterns.

**Findings.** All six correct-region examples passed. All ten negative or ambiguous examples were refused. A separate calculation confirmed every result.

**Limitations.** These are controlled examples and reuse earlier images. A local match locates writing; it does not read or classify it.

**Next step.** Apply the same rules to all19registered manuscript trace contexts, keeping every weak or inconclusive result.

[Protocol](../experiments/E460_FIXED_LOCAL_CONTEXT_CONTROLS_PROTOCOL.md), [summary](../results/E460/v1/summary.json), [audit](../results/E460/v1/independent_local_audit.json).
''',encoding='utf8')
dump(Path('results/E460/retention_validation.json'),dict(status='pass_fixed_local_controls',joint_registered_control_readiness=True,positive_contexts=6,negative_contexts=10,source_free_only=True,outputs_binding_delayed_explicit=True));print(dict(sealed=seal('E460',report,'E460 fixed local controls pass:6positive/10negative contexts,12fixtures and655360samples/640correlations independently agree; delayed output binding disclosed. Next fixed all19native contexts.',['src/imaging/local_context_agreement.py','tests/test_local_context_agreement.py','tools/local_context_execution.py','tools/independent_local_context_audit.py'],'Limited source-free local image qualification with overlap/reuse/delayed-binding limits',bindings)))
