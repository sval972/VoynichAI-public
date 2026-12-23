from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E459_preregistration.json');f=load('data/metadata/E459_pre_view_outputs_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E459/v1/summary.json');a=load('results/E459/v1/independent_projection_audit.json');assert s['all_views_permitted'] and a['status']=='pass';check_guard('E459_OUTLINE_PREPARATION');check_guard('E459_OUTLINE_AUDIT');b=load('results/E459/v1/display_binding.json')['display'];v=Path('data/metadata/E459_view_receipts.json');obs=Path('data/metadata/E459_visual_observations_v1.json');assert not v.exists() and not obs.exists()
dump(v,[dict(ordinal=i+1,path=q,sha256=sha(q),requested_detail='original',tool='functions.exec/tools.view_image',recorded_utc=datetime.now(timezone.utc).isoformat(),receipt_is_observer_record_not_independent_UI_telemetry=True) for i,q in enumerate([b['original_crop'],b['diagnostic']])])
dump(obs,dict(same_primed_observer=True,manual_views=2,candidate_mark_association='HANDWRITING',outline_to_ink_correspondence='UNKNOWN',physical_script_unit_sound_meaning_or_original_camera_truth='UNKNOWN',new_transcription_or_semantic_assignment=False,observations=['The unmodified institutional crop contains brown handwritten marks on parchment, with a painted/decorative edge near the upper-right corner.','The unchanged projected outline encloses a tall joined handwriting form with a curved upper connection; surrounding rounded writing remains outside most of the outline.','The coarse association is supported, but exact inclusion of every ink stroke and intrinsic unit boundaries remain unverified.'],limitations=['Same primed observer, not blind paleographic replication.','The fixed reference local box contains zero E456 fit/check pairs and zero E458 selected patch centers.','No alternate outline, transform, convention, crop or enhancement chosen from these views.'],physical_unit_label_readiness='NOT_READY',E456_primary_refusal_preserved=True))
report='reports/E459_CORRECTED_SAME_OUTLINE_ORIGINAL_VIEW_REPORT.md'
Path(report).write_text('''# E459 — Corrected same-outline projection reaches original handwriting

P1/P4 mechanical audit passes; P3 exploratory handwriting association supported by the same primed observer. Exact outline-to-ink correspondence and intrinsic physical units remain UNKNOWN. E456 keypoint refusal is unchanged; the display uses its frozen candidate with the separate E458 positive pixel evidence. No linguistic or OCR label adopted.

The same E438 ID1/source-index0 raw rational vertices are projected through E456 reference→wholeprocessed, E455 wholeprocessed→viewer, and E442 viewer→institutional center matrices, then the same unverified edge convention as earlier E443. Exact arithmetic applies estimated coefficients; it does not remove physical registration error. A fixed 39-institutional-pixel margin produces the unclipped original crop [4586,2634,4723,2761], 137×127. The diagnostic is 822×381, two 3× integer-repeat panels with a two-display-pixel magenta closed outline. No source edit, interpolation or enhancement.

Before viewing, the fixed old raw reference context [2293,214,2467,371] yielded zero E456 fit pairs, zero check pairs and zero E458 patch centers. This is sparse local evidence, not a locally calibrated alignment. We did not enlarge the window or select new points to improve the result. The global pixel-supported alignment and visual association remain distinct evidence.

The two fixed original-detail views show brown handwriting on parchment. The unchanged outline encloses a tall joined form with an upper curved connection; neighboring rounded forms lie mostly outside. This supports handwriting vicinity. The boundary includes background and exact strokes have not been independently labeled. No character name, sound, word, meaning or atomic unit count assigned. Earlier E443 nominal-map decoration and E445 processed-reference handwriting observations remain preserved; the new location supports a concrete source-frame mismatch hypothesis, not an assertion that all published annotations are erroneous or that source dates/versions coincide.

Thirty scientific fixtures pass. Prepared outputs were bound before the independent audit and the two views. Separate 3×3 rational algebra reproduces the composed map, all vertices, edge convention, margin and crop rounding. Independent scalar coverage and pixel-repeat construction reproduce all crop/diagnostic pixels. Pillow decoding/line rendering are shared; visual judgment is not independently replicated. Preparation/audit guards completed in 2.91/2.95 seconds without physical storage events. TRAIN only; no protected/class/transcription values, model change, GPU/Azure/network/contact/publication/reset.

Next: qualify a fixed local image-agreement diagnosis across the existing trace contexts, preserving all weak/undefined cases and the published-map comparison. Then use only source-grounded shape descriptions to examine whether joined forms can be decomposed consistently; semantic assignments still require separate evidence.

## Plain-language explanation

**Question.** Does the outline drawn on the processed reference land on writing when mapped to the manuscript picture?

**Approach.** We kept the same outline and used the newly supported image alignment. The crop and display were fixed and checked before looking.

**Findings.** It now surrounds a handwritten form. The older published alignment had placed it over decoration, suggesting a coordinate mismatch.

**Limitations.** This is one selected example, judged by the same observer. Its exact boundary and whether it represents one meaningful script unit are unknown. The earlier numerical checks did not directly cover this small location.

**Next step.** Check local image agreement systematically before studying more shapes or proposing readings.

[Protocol](../experiments/E459_SAME_OUTLINE_PIXEL_SUPPORTED_PROJECTION_PROTOCOL.md), [projection](../results/E459/v1/projection_plan.json), [audit](../results/E459/v1/independent_projection_audit.json), [original crop](../results/E459/v1/institutional_original_context.png).
''',encoding='utf8')
dump(Path('results/E459/retention_validation.json'),dict(status='pass_mechanics_exploratory_handwriting_association',candidate_mark_association='HANDWRITING',exact_boundary='UNKNOWN',physical_unit_truth=False,local_check_count=0,local_pixel_patch_centers=0,manual_views=2,E456_primary_refusal_preserved=True))
print(dict(sealed=seal('E459',report,'E459 same ID1 corrected original projection associates with handwriting;30fixtures/exact chain/crop/pixels pass. Zero local pairs/patch centers disclosed, exact ink boundary/unit UNKNOWN. Twelve bounded Rosettes views total. Next fixed local agreement.',['tools/E456_exact_frame_chain.py','tools/E443_fixed_projection.py','tools/E439_display_coordinates.py'],'Bounded same-outline original display, primed observer and sparse local evidence explicit',bindings)))
