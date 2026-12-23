from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E439_preregistration.json');f=load('data/metadata/E439_pre_view_display_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E439/v1/independent_alignment_display_audit.json');assert a['status']=='pass' and a['A2']=='UNKNOWN';check_guard('E439_ALIGNMENT_PREPARATION');check_guard('E439_ALIGNMENT_AUDIT')
report='reports/E439_FIXED_TRAIN_TRACE_ALIGNMENT_VIEW_REPORT.md';Path(report).write_text('''# E439 — Fixed outline does not establish a letter match

A1 and A3 pass for exact display preparation and auditing. A2 is UNKNOWN; the registered coarse handwriting-vicinity prediction is not met as a supported finding. Exact boundary-to-ink correspondence is also UNKNOWN. The selected published outline is not ready to serve as a physical glyph label. This limited result does not prove that all source annotations are wrong.

The predetermined candidate is region-1 ID1/source-index0. Its unchanged display rectangle [1296,802,1395,898] produces a pixel-exact 99 × 96 RGB crop. Exactly two views occurred: that original crop and a 1584 × 768 scientific diagnostic. The diagnostic's left panel is exact 8× integer pixel replication; the right repeats the same pixels plus the frozen closed polygon in magenta. Replication adds no detail. Original image/crop pixels remain unchanged and the diagnostic is explicitly an annotation display, not a replacement research source.

Observation: the crop contains brown/dark and green decorative marks above a roughly diagonal line of brown handwriting. The fixed outline lies above much of that lower writing line and encloses a brown mark beside decorative elements. At this resolution I cannot establish whether the outlined mark is the proposed script unit rather than part of the illustration, or whether its boundary follows a letter. This is a same-observer primed judgment, not independently blind paleography. No transcription or classification label was consulted.

Inference: coarse frame plausibility and exact coordinate arithmetic are insufficient for physical unit adoption. Source resolution and scan/crop correspondence need stronger evidence. E438's 19-map/195-vertex mechanical pass remains valid within its scope; it did not promise trace-to-ink accuracy. We do not move this outline, choose another candidate, adjust scale or create a transcription to rescue the prediction.

Five new display/pixel-repeat fixtures and 15 rectangle fixtures pass. Prepared outputs were bound before views. Independent audit checks original/crop pixels, exact rational display quantization, separately constructed integer replication and both view receipts. JPEG decoding and line rasterization share Pillow; visual judgment is not independently verified. Preparation/audit guards complete in 2.94/3.19 seconds with no physical storage events.

No new source transfer, protected native/known-script value, witness/tokenization change, model update, glyph count, meaning assignment, GPU, Azure, contact, publishing or reset. Next: use the existing institutional canvas metadata to register acquisition of the original TRAIN foldout scan. Its declared resolution is greater than the current viewer image, but matching the annotation frame remains a separate problem. Do not automatically carry low-resolution coordinates into the institutional scan.

## Plain-language explanation

**Question.** Does one published outline clearly match a letter in the picture?

**Approach.** We inspected one location chosen in advance. We showed its unchanged pixels beside the same pixels with the published outline, without moving it.

**Findings.** The match is unclear. The outline sits among marks close to writing and decoration, and the available picture has too little detail for a confident letter-boundary judgment.

**Limitations.** This is one example viewed by the same observer. It neither validates the annotation as a letter nor refutes the entire annotation collection. Enlarging pixels cannot recover missing detail, and nothing has been translated.

**Next step.** Obtain a preserved institutional image with more detail and establish its coordinate relationship before trusting any outline as a script unit.

[Protocol](../experiments/E439_FIXED_TRACE_IMAGE_ALIGNMENT_PROTOCOL.md), [original crop](../results/E439/v1/original_context.png), [diagnostic](../results/E439/v1/fixed_alignment_diagnostic.png), [observations](../data/metadata/E439_visual_observations_v1.json), [independent audit](../results/E439/v1/independent_alignment_display_audit.json).
''',encoding='utf8')
dump(Path('results/E439/retention_validation.json'),dict(status='pass_display_with_visual_correspondence_unknown',A1=a['A1'],A2=a['A2'],A3=a['A3'],exact_boundary_correspondence='UNKNOWN',coarse_prediction_met=False,manual_views=2,physical_glyph_truth='UNKNOWN',candidate_unit_readiness='NOT_READY'))
extras=['tests/test_E439_display_coordinates.py','src/imaging/annotation_geometry.py','tests/test_annotation_geometry.py'];note='E439 fixed ID1 trace view: 20 fixtures/exact crop/display/audit pass; coarse vicinity and fine ink correspondence UNKNOWN, prediction not supported. Two preregistered views only, original pixels unchanged; no coordinate rescue or glyph labels. Seek institutional TRAIN source resolution/frame evidence before physical unit adoption.'
print(dict(sealed=seal('E439',report,note,extras,'Exact scientific display audit passes; physical trace-to-letter correspondence remains unknown',bindings)))
