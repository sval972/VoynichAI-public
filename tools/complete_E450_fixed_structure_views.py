from pathlib import Path
from datetime import datetime,timezone
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
import numpy as np
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings
p=load('data/metadata/E450_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E450/v1');before=load(o/'pre_view_scope_binding.json');verify_bindings(before['bindings'])
assert load('data/metadata/folio_split.json')['f85_f86']['split']=='train'
views=[dict(ordinal=1,path=p['views'][0]['path'],detail_requested='original',tool_notice_resize_from=[3600,3551],tool_notice_resize_to=[3200,3156],no_additional_crop_overlay_or_original_pixel_change=True),dict(ordinal=2,path=p['views'][1]['path'],detail_requested='original',displayed_size=[2690,2659],no_additional_crop_overlay_or_original_pixel_change=True)]
obs=dict(utc=datetime.now(timezone.utc).isoformat(),observer='same_primed_assistant_not_independent_paleographer',views=views,reference_observation='Narrow near-circular cyan-gray writing annulus, bright strokes, center and exterior black excluded, coarse blocks; bright horizontal seam-like bands at left/right near ring midheight.',original_context_observation='Broad near-circular structure, dense nested decoration and colored paint in center/exterior, writing in an outer annular band and radial/central positions; strong horizontal fold/crease.',coarse_ring_layout_correspondence='SUPPORTED_PRIMED_COARSE_LAYOUT_ONLY',exact_point_original_boundary_or_dated_source_correspondence='UNKNOWN',orientation_scale_origin_or_word_reading_assigned=False,physical_unit_readiness='NOT_READY')
dest=o/'visual_observations.json';assert not dest.exists();dump(dest,obs)
for spec in p['views']:
    with Image.open(spec['path']) as im:im.load();assert im.mode=='RGB' and list(im.size)==spec['size']
with Image.open('data/raw/E440_Yale_TRAIN/foldout.jpg') as im:a=np.asarray(im.crop(p['target_box'])).copy()
with Image.open(p['views'][1]['path']) as im:b=np.asarray(im).copy()
assert np.array_equal(a,b) and hashlib.sha256(a.tobytes()).hexdigest()==before['context_pixel_sha256']
assert len(views)==p['maximum_views']==2;verify_bindings(p['bindings']);verify_bindings(before['bindings'])
dump(o/'independent_scope_pixel_audit.json',dict(status='pass_source_scope_and_exact_pixels',maximum_views=2,recorded_views=2,context_pixel_sha256=before['context_pixel_sha256'],original_context_reextracted_exact=True,Pillow_decode_shared=True,visual_judgment_independent=False,reference_display_resize_disclosed=True,no_new_fit_or_letter_reading=True))
report='reports/E450_FIXED_WHOLE_REFERENCE_STRUCTURE_REPORT.md'
Path(report).write_text('''# E450 — Reference isolates a writing ring; context contains substantial decoration

V1/V3 exact source/scope/pixel checks pass. V2 coarse ring-layout resemblance is SUPPORTED by the same primed observer; exact point correspondence, orientation/scale/origin and original glyph boundary remain UNKNOWN. No fitted map or letter reading is added.

Exactly two fixed views: whole processed reference3600×3551 and original institutional context2690×2659 from the unchanged E447/E449 box. The reference is a narrow near-circular cyan-gray band with bright writing, black excluded interior/exterior and coarse pixels. Bright seam-like bands appear at left/right near ring midheight. The institutional context has annular writing plus dense nested decoration/paint and radial/central writing, with a strong horizontal fold/crease. These coarse similarities are not independent image registration or semantic interpretation.

Inference: a masked writing-only reference is being compared with a broadly decorated target. Feature competition is a concrete diagnostic candidate: a capped detector may allocate target features mainly to details excluded from the reference. This run does not count that effect or establish it caused E447/E449 failure. Unknown coordinate/processing history and non-affine differences remain alternatives.

Original sources unchanged. The first view requested original detail but the tool disclosed screen resize3600×3551→3200×3156; this is recorded, not asserted as a pixel-exact screen view. The second was displayed2690×2659. Original source dimensions/pixels are retained. Independent re-extraction matches the target context exactly; view counts and frozen hashes audited. Pillow shared, visual judgments not independent. No extra crop/enhancement/rotation/flip/overlay, OCR/class/transcription/protected values, GPU/Azure/network/contact/publication/reset.

Next: register a geometry-only detector-coverage diagnosis using existing frozen E447 feature points and a fixed black-exclusion support mask. Count where features lie without fitting a new map or naming letters. Preserve the failed native fits; no threshold sweep.

## Plain-language explanation

**Question.** What information is available in the reference compared with the original area?

**Approach.** We viewed the complete reference and the already fixed original area, with no new crop or altered outline.

**Findings.** The reference keeps a thin writing ring and hides most other detail. The original area has much decoration as well as writing, and its broad ring layout resembles the reference.

**Limitations.** Similar layouts do not prove exact locations. The same observer judged both, and we have not read or identified any letter.

**Next step.** Check whether the image matcher concentrated on decoration absent from the reference, before changing the method.

[Protocol](../experiments/E450_FIXED_WHOLE_REFERENCE_CONTEXT_VIEW_PROTOCOL.md), [observations](../results/E450/v1/visual_observations.json), [scope/pixel audit](../results/E450/v1/independent_scope_pixel_audit.json).
''',encoding='utf8')
dump(Path('results/E450/retention_validation.json'),dict(status='pass_bounded_views_with_coarse_ring_resemblance',manual_views=2,total_Rosettes_views_now=10,original_unit_frame='UNKNOWN',physical_unit_readiness='NOT_READY',new_fitted_maps=0))
print(dict(sealed=seal('E450',report,'E450 two fixed whole-reference/context views: writing-only annulus vs densely decorated original, coarse ring resemblance supported by primed observer; exact frame/unit unknown. Source pixels/scope pass; next fixed detector-coverage diagnosis.',[],'Bounded TRAIN visual geometry diagnosis, no quantitative frame acceptance or reading',p['bindings'])))
