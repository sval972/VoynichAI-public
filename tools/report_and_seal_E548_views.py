from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E548_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E548_stage_A_observation_freeze.json')['bindings'],**load('data/metadata/E548_stage_B_observation_freeze.json')['bindings'],**load('data/metadata/E548_native_view_input_binding.json')['bindings']};verify_bindings(bindings)
for tag in ['E548_FIXED_PRIMARY_FULL_VIEW_READINESS','E548_FIXED_COMPETING_COORDINATE_CROPS','E548_INDEPENDENT_FIXED_CROP_PIXEL_AUDIT']:check_guard(tag)
a=load('results/E548/v1/independent_pixel_geometry_exposure_audit.json');assert a['status']=='pass';full=load('data/metadata/E548_full_view_observation.json');obs=load('data/metadata/E548_coordinate_observations.json');assert obs['P2']=='UNKNOWN_COMPETING_WRITING_WITH_EDGE_DIFFERENCES';report='reports/E548_FIXED_COORDINATE_VIEWS_REPORT.md';assert not Path(report).exists()
Path(report).write_text(f'''# E548 — Fixed annotation views reveal differing completeness, not unique alignment

P1single-observer coarse upright/page-layout compatibility: PASS. P2specific coordinate/containment comparison: **UNKNOWN**. Both fixed contexts contain writing. The H-minus-y core appears to contain a more complete compact group of low loop/arch-like traces and a rightward curved ending, with visible side margins. The unflipped core cuts through taller curved marks and lower/left ink. This descriptive difference favors the proposed placement, but author intent and whether a box was meant to select a whole or part remain unknown. No character count, reading or source-category match is certified.

Exactly five fixed views were used: primary full frame, H-minus-y context/core display, unflipped-y context/core display. The first full frame was displayed2816x3568from2972x3766with an explicit tool resize notice; four derived views had none. Core displays use exact4xinteger repetition, not interpolated detail. Unmarked raw crops, source bytes, view records and checksums remain preserved. No added contrast, sharpening, coordinate adjustment, OCR or transcription. The left-edge adjacent-leaf fragment and holes in the whole-page view supply no interpreted text or ownership.

The source/file/frame gates passed before derived views. Independent scalar audit rederived the two containing boxes from raw annotation geometry and checked {a['derived_pixels_checked']:,} crop/display pixels and all five exposure counts without importing production crop/repetition helpers. Pillow decoding remains shared. This validates the displayed coordinates and pixels, not the subjective visual judgments; one primed nonexpert observer and TRAIN discovery are explicit limitations. All physical guards clean, no protected page, GPU or Azure use. The view budget is exhausted; new questions need a new protocol.

## Plain-language explanation

**Question.** Does the proposed coordinate conversion put the first annotation on a complete piece of writing, rather than an accidental fragment?

**Approach.** We froze two competing boxes and inspected only their fixed contexts and enlarged pixel-preserving displays.

**Findings.** The proposed box looks more complete, but both versions contain writing. We kept the alignment conclusion uncertain instead of turning one plausible picture into proof.

**Limitations.** We still do not know whether the annotator intended one letter, a compound shape or part of a letter. Enlarging pixels adds no new image information.

**Next step.** Use the separately frozen all15box geometric diagnostics and category-hidden physical inventory; do not infer sounds or count primitive characters from this crop.
''',encoding='utf8')
dump(Path('results/E548/retention_validation.json'),dict(status='pass_pixel_geometry_and_preserved_visual_uncertainty',P1='PASS_COARSE_OBSERVER_ONLY',P2=obs['P2'],manual_views=5,manual_view_budget_exhausted=True,primitive_units_or_meaning=False))
print(dict(sealed=seal('E548',report,'E548 fivefixedTRAINviews: coarseframecompatible; bothcoordinatecontextscontainwriting with differentedgecompleteness, P2UNKNOWN. Allcrop/displaypixels audited; no charactercount or reading.',[],'Fixed TRAIN photographic/coordinate observations with unresolved alignment and no primitive unit claim',bindings)))
