from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E445_preregistration.json');f=load('data/metadata/E445_pre_view_display_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E445/v1/independent_alignment_display_audit.json');b=load('results/E445/v1/display_binding.json');assert a['status']=='pass' and a['A2']=='SUPPORTED_COARSE_VICINITY';check_guard('E445_ALIGNMENT_PREPARATION');check_guard('E445_ALIGNMENT_AUDIT')
report='reports/E445_DIRECT_PROCESSED_REFERENCE_TRACE_VIEW_REPORT.md';Path(report).write_text('''# E445 — Raw outline matches writing vicinity in processed reference

R1 and R3 pass for exact display/retention. R2's coarse handwriting-vicinity prediction is SUPPORTED by the same primed observer; exact original-ink boundary correspondence remains UNKNOWN. The unchanged candidate plausibly encloses a writing form in raw reference coordinates, while its nominal folio placement previously lay over decoration. This points to a source-frame hypothesis, not a translated character or independently certified label.

Region-1 candidateID1/source-index0 and raw vertices are unchanged from E438. The raw envelope plus39reference pixels gives the preregistered context[2293,214,2467,371],174×157. No folio/image-registration map is used. Exactly two views: pixel-exact processed context, then1044×471diagnostic with3×integer replication left and the same pixels plus frozen magenta polygon right. The original processed JPEG and crop are unchanged; no post-view selection or fitted correction.

Observation: bright handwriting forms sit on a muted dark cyan/gray field, with black excluded areas near the context edges. The fixed outline encloses a tall joined form with a curved feature near its top, among rounded writing forms. Local pixels are visibly coarse/blocky. This is a candidate enclosure judgment; no script class, letter name, word, stroke count, sound or meaning is assigned, and processed glow/exclusion boundaries are not original ink boundaries.

Inference: the raw tracing has a plausible connection to this reference candidate. The unresolved link may lie between the original tracing crop and the published folio transform. Alternative processing/version or annotation interpretations remain possible; one same-observer processed view cannot resolve them. E439 UNKNOWN and E443 illustration association remain intact under their original sources/conventions. We do not retroactively move either earlier outline.

Twenty qualified display/rectangle fixtures pass. Prepared pixels/coordinates/hashes bound before views. Independent audit reproduces original processed crop pixels, integer display quantization/replication and exact two-view/source-role scope. Pillow decoder/line renderer shared; visual judgment not independently verified. Preparation/audit guards2.98/3.03seconds, no physical storage events.

No new source transfer, protected native/known-script value, classification/transcription consultation, original pixel enhancement/rotation/mask, model update, corpus/tokenization/role change, GPU, Azure, contact, publication or reset. Physical unit label readiness remains NOT_READY_PENDING_ORIGINAL_SOURCE_FRAME. Next: register source-free partial-frame/inverted-polarity controls for the unchanged affine estimator. If they pass, separately test the processed reference against a fixed institutional context, preserving failure and no coordinate/descriptor tuning.

## Plain-language explanation

**Question.** Does the outline fit the picture whose coordinate dimensions match the tracing file?

**Approach.** We placed the same outline directly in that processed picture, without the disputed map to the whole manuscript page, and viewed one area fixed in advance.

**Findings.** Here the outline surrounds a plausible handwritten form. In the earlier institutional view it landed over decoration. That difference gives us a concrete coordinate-frame problem to investigate.

**Limitations.** The reference is processed and coarse, and the same observer judged it. We have not proved its relation to original ink or established what the form represents. A shape match is not a reading.

**Next step.** Test a fixed method for matching processed partial pictures to originals, then use checked geometry to investigate this reference's true location.

[Protocol](../experiments/E445_DIRECT_REFERENCE_FIXED_TRACE_VIEW_PROTOCOL.md), [processed crop](../results/E445/v1/original_context.png), [diagnostic](../results/E445/v1/fixed_alignment_diagnostic.png), [observations](../data/metadata/E445_visual_observations_v1.json), [audit](../results/E445/v1/independent_alignment_display_audit.json).
''',encoding='utf8')
assert b['original_crop']['size']==[174,157] and b['diagnostic']['size']==[1044,471]
dump(Path('results/E445/retention_validation.json'),dict(status='pass_reference_vicinity_with_original_unit_frame_unknown',R1=a['A1'],R2=a['A2'],R3=a['A3'],exact_boundary_correspondence='UNKNOWN',manual_views=2,raw_coordinate_candidate_unchanged=True,no_folio_map_used=True,physical_unit_label_readiness='NOT_READY_PENDING_ORIGINAL_SOURCE_FRAME'))
extras=['tests/test_E439_display_coordinates.py','src/imaging/annotation_geometry.py','tests/test_annotation_geometry.py'];note='E445 same raw ID1 reference view:20fixtures/exact174×157crop/two-view display audit pass, same primed observer supports handwriting vicinity; exact ink/unit UNKNOWN. No folio transform or refit. Contrast with E443 decoration suggests crop/frame gap; next source-free partial/polarity registration controls before native fit.'
print(dict(sealed=seal('E445',report,note,extras,'Processed-reference candidate enclosure plausible; original frame and intrinsic unit remain unqualified',bindings)))
