from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E477_preregistration.json');f=load('data/metadata/E477_completed_outputs_binding_v1.json')
bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
check_guard('E477_ORIENTED_CONTEXTS');check_guard('E477_ORIENTED_CONTEXT_AUDIT')
s=load('results/E477/v1/summary.json');a=load('results/E477/v1/independent_context_audit.json')
assert a['status']=='pass' and s['accepted']==47
report='reports/E477_COMPLETE_BASELINE_ORIENTED_CONTEXT_REPORT.md'
Path(report).write_text('''# E477 — All 47 broad original-image contexts are geometrically available

All 47 fixed annotation vectors produced in-support oriented institutional-image contexts; none required clipping or padding. Their shared across-baseline interval is[-102,24]institutional pixels, a height of126. The along interval encloses each baseline and any linked polygon with a fixed24-pixel margin. This preserves every source ordinal and provisional literal label, including the28vectors without a gallow polygon.

These are broad baseline contexts, not independently verified word crops. Their common height is derived from the nineteen supplied outlines, and their boundaries may include neighboring writing or decoration. The annotation direction is a source convention, not physical reading-direction truth. No manual image views or recognition inference occurred in this experiment.

Sixteen fixtures passed. The independent audit recomposed the exact estimated affine chain, reprojected every endpoint and polygon, rebuilt the common/per-vector geometry and checked every sampled pixel. It audited852,390pixels:1,704,780coordinate values and2,557,170color values. Maximum coordinate discrepancy1.82e-12; maximum intensity discrepancy7.38e-11, both below the fixed1e-8tolerance. Float64 samples and all source coordinates are preserved without intensity rounding. Shared image decoding and float libraries remain disclosed.

E456's original keypoint-support refusal remains unchanged, and E461's two local alternative-coverage refusals are not overturned by this preparation. Separate pixel evidence supports exploratory use of the candidate frame. Exact implementation agreement does not independently validate the outside author's labels, word extent, glyph segmentation or interpretation.

Registration froze the complete geometry before production. Outputs were bound before audit. Arrays occupy28,520,847bytes. Producer body4.06seconds; guarded production/audit7.09/17.08seconds. Physical storage events:none. Same already exposed TRAIN foldout, no protected values, new sources, corpus changes, GPU, network, Azure or model updates.

Next a separately frozen zero-update recognition canary may test the established known-script reader against these weak labels, with blank and wrong-label controls. Its scores must be described as agreement with proposed transliterations, never translation accuracy or independent ground truth.

## Plain-language explanation

**Question.** Can we prepare pictures around every proposed word guide, despite the writing turning around the page?

**Approach.** We aligned all47guides with the original image and kept one broad common picture height. We refused to invent pixels outside the image.

**Findings.** All47contexts fit inside the image, and every calculated pixel passed an independent check.

**Limitations.** A correctly extracted picture can still include extra writing, and its proposed typed reading can still be wrong. These are not confirmed word boundaries or meanings.

**Next step.** Test image-recognition transfer with fixed controls while keeping the labels provisional.

[Protocol](../experiments/E477_COMPLETE_BASELINE_ORIENTED_CONTEXT_PROTOCOL.md), [complete contexts](../results/E477/v1/complete_context_ledger.json), [independent audit](../results/E477/v1/independent_context_audit.json).
''',encoding='utf8')
dump(Path('results/E477/retention_validation.json'),dict(status='pass_geometric_context_preparation',
 contexts=47,accepted=47,manual_views=0,physical_word_or_label_truth=False))
print(dict(sealed=seal('E477',report,
 'E477 all47broad baseline contexts are in support;16fixtures and852,390independently sampled pixels pass. Weak labels, word bounds and reading direction remain unverified; no views or recognition.',
 ['tools/E477_oriented_context_plan.py','tests/test_E477_oriented_context_plan.py'],
 'Complete broad TRAIN oriented image contexts, not word segmentation or label truth',bindings)))
