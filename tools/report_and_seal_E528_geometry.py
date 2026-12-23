from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E528_preregistration_v2.json');f=load('data/metadata/E528_output_binding_v2.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);assert load('results/E528/v2/independent_literal_geometry_audit.json')['status']=='pass'
for tag in ['E528_TRAIN_GEOMETRY_ONLY','E528_TRAIN_GEOMETRY_AUDIT','E528_LITERAL_SERIALIZATION_V2','E528_LITERAL_GEOMETRY_V2_AUDIT']:check_guard(tag)
report='reports/E528_TRAIN_ANNOTATION_GEOMETRY_READINESS_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E528 — TRAIN-only geometry is readable; raster coordinates remain unverified

The selector-first reader admits 640 annotation records linked to the frozen77 TRAIN metadata image IDs, with at least one record for each of those77 images. It decodes image_id before any other requested annotation value and skips non-TRAIN geometry as uninterpreted bytes. Separate transcription/notes/category/hand fields and every pixel remain unopened. graph_id is retained only as provenance, without a label join. Raw source archive, exact projected fields, source line numbers and all earlier metadata refusals remain preserved.

The strict JSON v1 application passes fifteen fixtures and then refuses all640 strings. Its audit independently reproduces that result. The stored field uses single-quoted object syntax; the name geo_json did not guarantee valid JSON serialization. This is a format-coverage limit, not evidence of corrupt annotations, a failed coordinate hypothesis or disk trouble.

A separately registered outcome-informed v2 qualifies a bounded serialization view: strict JSON with duplicate/nonfinite rejection, or a restricted Python literal AST. Calls, names, comprehensions, tuples/sets/bytes, unpacking, duplicate/non-string keys and excessive size/depth are refused; no code executes. Exact original strings remain alongside a derived canonical JSON view and hashes. Ten serialization fixtures and fifteen retained geometry/gate fixtures pass. Invalid-syntax/nonfinite classification changes are explicit serialization refusals, not rescued geometric fits. Geometry/range rules remain unchanged.

All640 v2 records yield finite closed single-ring candidates with nondegenerate bounding rectangles. Every candidate fits x∈[0,declared width], y∈[0,declared height]; none fits the registered negative-Y or unit-square ranges. This is a numeric range observation on already permitted TRAIN discovery annotations. It does not establish top-versus-bottom origin, pixel scale, image version, rotation meaning, polygon topology, a correct physical boundary or one primitive character. A source projection label likewise cannot establish a geographic coordinate system merely from its name.

Independent byte projection and selector-before-geometry checks reproduce the admitted rows. Independent canonical-value and sorted-extrema arithmetic reproduce all640 serialization/range results; JSON/AST and tar primitives are shared and disclosed. No claim of independent parser or paleographic replication is made. All four storage guards close cleanly in about three seconds each. No new SQL read is needed for v2: it reuses the frozen v1 TRAIN projection. No network, GPU, Azure, native pixel view, graph-label interpretation, protected geometry, model fitting or language/sound assignment occurs.

The source is Torsten Timm's third-party [Archetype dataset](https://zenodo.org/records/18827108), with annotation/database CC BY4.0 and separately scoped Yale image terms. Its selections remain discovery aids, not blind ground truth or fresh confirmation. Next pin the relevant annotation-software coordinate/cutout logic and verify exact image identity before any crop or physical claim. Range fit alone does not license a source-frame conversion, and uncertain metadata images stay excluded. The separate 1.9GB image archive remains unopened.

## Plain-language explanation

**Question.** Can we safely read the boxes marking shapes on allowed training pages?

**Approach.** We checked page identity before reading a box, kept all other pages out, and verified the stored number format. The first format reader refused the strings; a separately tested restricted decoder reads them without running code.

**Findings.** We now have640 readable annotation shapes across77 permitted image records. Their numbers fit the stated image-size ranges.

**Limitations.** We have not checked the actual pictures. The numbers might use a different origin or image version, and a marked shape is not automatically a character or a sound.

**Next step.** Establish coordinate conventions and exact image correspondence before using these shapes for manuscript measurements.
''',encoding='utf8')
dump(Path('results/E528/retention_validation.json'),dict(status='pass_TRAIN_geometry_serialization_frame_unverified',TRAIN_annotations=640,TRAIN_image_metadata_IDs=77,v1_JSON_refusals=640,v2_fixtures=25,finite_ring_candidates=640,positive_range_candidates=640,native_pixels_and_nonTRAIN_geometry_decoded=0,coordinate_frame_unverified=True))
extra=['src/corpus/train_copy_projection.py','src/corpus/bounded_geometry_literal.py','src/imaging/annotation_geometry_probe.py','src/imaging/annotation_geometry_probe_v2.py','tests/test_training_geometry_projection.py','tests/test_training_geometry_projection_v2.py','tests/test_bounded_geometry_literal.py']
print(dict(sealed=seal('E528',report,'E528 gates640 TRAIN annotation geometries/77 images; v1 all640JSON refusals preserved, bounded literal v2 qualifies25fixtures and allfinite positive-range rings. Shared primitives disclosed, frame/primitive units unverified; no protected geometry or pixels.',extra,'TRAIN-only third-party geometry serialization and range readiness, not physical units or frame verification',bindings)))
