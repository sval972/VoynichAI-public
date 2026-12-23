from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E463_preregistration.json');f=load('data/metadata/E463_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E463/v1/summary.json');a=load('results/E463/v1/independent_orientation_audit.json');assert a['status']=='pass';check_guard('E463_ORIENTATION_HINTS');check_guard('E463_ORIENTATION_AUDIT');report='reports/E463_ORIENTATION_HINT_CONVENTION_FAILURE_REPORT.md';Path(report).write_text('''# E463 — Numeric hints are complete but the predicted angle convention fails

P1complete numeric metadata and P3whitelist retention pass; P2FAIL_OR_UNKNOWN. All19XY-pair vectors are nonzero, but zero of19stored inclinations agree with those vector angles within the fixed1degree tolerance when interpreted as degrees. The registered prediction required17. This specific inclination-as-baseline interpretation is unsupported; the source is not thereby shown wrong.

All four fixed convention comparisons retained:XYpairs/degrees0, XYpairs/radians1, groupedXY/degrees0, groupedXY/radians0. None replaces the primary gate. No offset/sign/axis/normalization search follows. The x1/y1/x2/y2 numeric tuple equals wordVec in zero of19cases; these fields remain separate hints, not automatically the same endpoint geometry. WordVec convention, inclination role, direction and ring-center meaning remain unverified as physical writing facts.

Six scientific fixtures pass. Separate source parsing with rational decimal extraction and complex-phase angles reproduces all19records, four comparisons perrecord and exact field/equality counts. No token, attribute, class, review or shape string enters outputs; only prescribed numeric source fields and integerIDs. Raw JSON/source-index/physicalTRAINroles and old source versions unchanged. Completed outputs bound before audit; guards3.05/3.04seconds clean. No pixel views, protected values, corpus/model changes, GPU/Azure/download/contact/publication/reset.

Observation: source geometry metadata is available but the predicted equality does not hold. Inference: physical shape analysis cannot silently take inclination as the word-vector angle. Alternative explanations include a different geometric role, unit convention or reference direction; none is adopted here. Pinned E433token-placement code does not by itself define this separate gallow inclination field. Numerical conformance is not an independent paleographic label.

Next seek documented orientation definitions or controlled physical direction constraints before orientation-aware measurements. In parallel obtain period-relevant Indic handwritten comparison metadata under a bounded source protocol for H012, with European controls and modern-font limitations explicit. Do not transform native crops to rescue angle equality or identify Hindi from appearance. H013illustration-name roles remain unresolved.

## Plain-language explanation

**Question.** Can the stored angle tell us which direction the writing follows?

**Approach.** We checked19numeric records under four fixed interpretations, without looking at new pictures or reading labels.

**Findings.** The numbers are available, but the interpretation we expected fails. None of the19main comparisons matches closely enough. A second calculation confirms this.

**Limitations.** The stored angle may describe another part of the shape. This does not show the annotations are wrong or reject a script/language hypothesis.

**Next step.** Establish a documented direction convention or independent image constraint before using these angles in a shape comparison.

[Protocol](../experiments/E463_SOURCE_ORIENTATION_HINTS_PROTOCOL.md), [summary](../results/E463/v1/summary.json), [audit](../results/E463/v1/independent_orientation_audit.json).
''',encoding='utf8');dump(Path('results/E463/retention_validation.json'),dict(status='pass_source_arithmetic_primary_convention_failure',records=19,orientation_convention_supported=False,physical_direction_truth=False,semantic_fields_used=False,manual_views=0));print(dict(sealed=seal('E463',report,'E463numeric orientation hints complete but predictedXYpair/degrees equality fails0/19;6fixtures/independent19record audit pass. No angle rescue, source direction remains unknown. No views/classes/text.', ['tools/E463_orientation_hints.py','tests/test_E463_orientation_hints.py'],'Numeric-only source orientation hypothesis with negative primary result',bindings)))
