from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E472_preregistration.json')
f=load('data/metadata/E472_completed_outputs_binding_v1.json')
bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
check_guard('E472_SAMPLING_CONTROLS');check_guard('E472_SAMPLING_AUDIT')
a=load('results/E472/v1/independent_sampling_audit.json')
assert a['status']=='pass' and a['maximum_error']<=1e-10
report='reports/E472_ORIENTED_SAMPLING_CONTROLS_REPORT.md'
Path(report).write_text('''# E472 — Oriented image sampling passes its source-free controls

All four positive controls passed: identity, quarter turn, oblique alignment and reversal. The two negative controls correctly refused an out-of-bounds rectangle and non-orthogonal axes. Eight correctness fixtures passed, including exact border-center sampling and refusal of non-finite coordinates or unsuitable image data.

The separate scalar audit reconstructed every coordinate and bilinear color value with exact rational calculations: 15,360 output scalar comparisons and 49,152 source scalar checks. Maximum discrepancy was 2.84 × 10^-14, below the frozen 10^-10 tolerance. Output floats and all source coordinates are retained; no border fill, clipping or integer intensity rounding was used.

This qualifies the numerical sampling implementation for the specified cases. It does not validate any manuscript baseline, word boundary, reading direction, glyph division, handwriting model or language hypothesis. The coordinate ramp is synthetic; success is engineering evidence, not decipherment progress in itself.

Completed outputs were bound before independent audit. Producer body took 0.49 seconds; guarded production and audit took 3.04 and 3.07 seconds. No physical storage events occurred. No manuscript or known-script images were read, no manual views occurred, and no model, corpus, GPU or cloud resources were used.

Next assess the source's proposed token labels and numeric word-vector coverage under a separate frozen protocol. If usable, a bounded native image/text canary can test whether proposed annotations are consistent with the image; its labels must remain explicitly weak, and no recognition score should be interpreted as translation.

## Plain-language explanation

**Question.** Can the software reliably turn an image region so that a writing direction becomes horizontal?

**Approach.** We used artificial pictures where every correct pixel position is known and tested four directions plus two invalid inputs.

**Findings.** The valid pictures were sampled correctly, and the invalid requests were refused.

**Limitations.** A reliable image tool cannot tell us which manuscript marks form a word or what they mean.

**Next step.** Check whether the existing annotation source provides usable proposed word labels before testing image recognition.

[Protocol](../experiments/E472_ORIENTED_SAMPLING_CONTROLS_PROTOCOL.md), [summary](../results/E472/v1/summary.json), [independent audit](../results/E472/v1/independent_sampling_audit.json).
''',encoding='utf8')
dump(Path('results/E472/retention_validation.json'),
     dict(status='pass_source_free_sampling',positives=4,refusals=2,
          native_geometry_or_language_truth=False))
print(dict(sealed=seal('E472',report,
 'E472 oriented sampler passes four analytic cases and two strict refusals; eight fixtures and exact scalar audit agree within 2.84e-14. Native word geometry remains unqualified.',
 ['src/imaging/oriented_sampling.py','tests/test_oriented_sampling.py'],
 'Source-free oriented pixel sampling correctness, no manuscript or language inference',bindings)))
