from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E438_preregistration.json');f=load('data/metadata/E438_completed_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E438/v1/independent_map_audit.json');s=load('results/E438/v1/summary.json');assert a['status']=='pass' and s['Q2']=='PASS_DECLARED_FRAME_AND_IMAGE_ENVELOPES';check_guard('E438_FIXED_TRACE_MAP');check_guard('E438_FIXED_TRACE_MAP_AUDIT')
report='reports/E438_FIXED_TRAIN_TRACE_COORDINATE_MAP_REPORT.md';Path(report).write_text('''# E438 — All candidate trace coordinates map inside the image

Q1, Q2 and Q3 pass for the registered mechanical coordinate convention. All 19 candidate outlines and 195 vertices map inside the 2412 × 2375 image using the published region-1 transform, with no numerical fitting. Physical trace-to-ink agreement and letter identity remain UNKNOWN. This qualifies a coordinate calculation, not the annotations as ground truth.

The actual source CSV schema is parsed under a new protocol; E437's original unsupported column prediction remains unchanged. Exactly one row identifies paragraph 1. Numeric transform: origin (829.85,787.04), scale 4.6164, offsets (0,0). Mapping is folio = origin + offset + crop / scale. Our interpretation of offsets follows the already preserved viewer's tile placement and coordinate scaling; the selected zero offsets mean this result does not empirically resolve nonzero-offset provenance. Documentary coordinate summary here is below 50 new words per code source, with no quotations.

The declared trace frame is 3600 × 3551. All 19 raw polygon envelopes are contained in that frame, all map inside the candidate image, and all have exact inverse round trips. Sixteen mapped envelopes are contained in the source region-1 envelope; three are not. Those three are retained separately rather than excluded or used to adjust the transform. Envelope containment is weaker than polygon/ink agreement and does not tell us whether a word or sign annotation is correct.

Eight new parser/affine fixtures and 15 existing rectangle fixtures pass before native mapping. An independent audit uses manual integer numerator/denominator arithmetic, separate CSV parsing and independent envelope comparisons to reproduce every mapped vertex and bound exactly. Completed outputs were bound before audit. No image was decoded or viewed in this experiment, and no transcription/classification/role strings were emitted as linguistic features.

The smallest integer candidate ID is 1, selected without class information. Its future envelope-plus-39 display plan is [1296,802,1395,898], a 99 × 96 rectangle with no clipping. This plan was frozen before any later crop or view. A subsequent registered diagnostic may compare that location with its candidate outline; E438 does not perform it. No alternative candidate or fitted transform may be substituted to improve agreement.

Producer body 0.32 seconds; mapping/audit guards 2.95/3.03 seconds with zero physical storage events. No source transfer, protected value, native witness/tokenization change, model update, GPU, Azure, contact, publishing or reset. Original scan/crop provenance, image resolution adequacy, physical units, annotator agreement and language remain unknown.

## Plain-language explanation

**Question.** Can we translate the tracing file's coordinates into positions on the manuscript picture?

**Approach.** We tested the calculation on simple examples, then used the published numbers once for every candidate outline. A separate calculation checked the results.

**Findings.** All 19 outlines land inside the picture. Three reach outside the broader region boundary; we kept them and recorded that difference. We also fixed one location to inspect next.

**Limitations.** A coordinate landing inside a picture can still point to the wrong ink. This test has not shown that any outline correctly describes a letter, and it has not translated anything.

**Next step.** Compare the fixed location with its outline, preserving any mismatch rather than moving the outline until it fits.

[Protocol](../experiments/E438_FIXED_TRACE_COORDINATE_MAP_PROTOCOL.md), [mapped records](../results/E438/v1/mapped_records.json), [independent audit](../results/E438/v1/independent_map_audit.json), [fixed future view plan](../results/E438/v1/fixed_future_view_plan.json).
''',encoding='utf8')
dump(Path('results/E438/retention_validation.json'),dict(status='pass_mechanical_map_only',Q1=s['Q1'],Q2=s['Q2'],Q3=a['Q3'],candidate_records=19,exact_vertices=195,mapped_image_contained=19,mapped_region_contained=16,manual_views=0,physical_glyph_and_language_truth='UNKNOWN'))
extras=['src/imaging/annotation_frame_map.py','tests/test_annotation_frame_map.py','src/imaging/annotation_geometry.py','tests/test_annotation_geometry.py']
note='E438 fixed published map: 23 fixtures/19 candidate polygons/195 vertices match independent integer arithmetic, all inside source image and raw trace frame. 16/19 inside region envelope; three retained outside. Smallest-ID1 future crop [1296,802,1395,898] frozen, no image/view or fitting; physical ink/unit truth unknown. Next bounded fixed trace alignment view.'
print(dict(sealed=seal('E438',report,note,extras,'Exact TRAIN coordinate calculation qualified; physical trace-to-ink agreement untested',bindings)))
