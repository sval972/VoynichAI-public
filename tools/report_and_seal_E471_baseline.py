from pathlib import Path
from datetime import datetime, timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E471_preregistration.json')
f=load('data/metadata/E471_pre_view_outputs_binding_v1.json')
bindings={**p['bindings'],**f['bindings']}
verify_bindings(bindings)
check_guard('E471_BASELINE_PREPARATION')
check_guard('E471_BASELINE_AUDIT')
a=load('results/E471/v1/independent_baseline_display_audit.json')
b=load('results/E471/v1/display_binding.json')
assert a['status']=='pass' and b['all_views_permitted']
receipt=Path('data/metadata/E471_view_receipts.json')
assert not receipt.exists()
d=b['display']
dump(receipt,[dict(ordinal=i+1,path=path,sha256=sha(path),
                   requested_detail='original',original_size=size,
                   tool_rendered_size=size,tool_resize_notice=False,
                   recorded_utc=datetime.now(timezone.utc).isoformat(),
                   receipt_is_observer_record_not_independent_UI_telemetry=True)
              for i,(path,size) in enumerate([(d['original_crop'],[148,127]),
                                             (d['diagnostic'],[888,381])])])
dump(Path('data/metadata/E471_visual_observations_v1.json'),
     dict(id=1,source_index=0,same_primed_observer=True,
          coarse_baseline_along_writing='SUPPORTED',
          description='The line runs below and approximately along the nearby writing band. The outline encloses a tall joined form above it.',
          exact_word_boundaries='UNKNOWN',physical_reading_direction='UNKNOWN',
          ordered_glyph_identity='UNKNOWN',intrinsic_unit_count=None,
          manual_views=2,previous_Rosettes_views=14,total_Rosettes_views=16,
          reference_crop_not_manually_viewed=True,
          no_character_names_sounds_or_meanings=True))
report='reports/E471_SAME_ID1_BASELINE_CONTEXT_REPORT.md'
Path(report).write_text('''# E471 — One documented baseline follows the nearby writing band

The same primed observer rates the coarse baseline-to-writing association SUPPORTED for the previously fixed ID1. The line runs below and approximately along the writing band; the selected tall joined form lies above it. Exact word boundaries, physical reading direction and ordered glyph identity remain UNKNOWN. No character names, unit counts, sounds or meanings were assigned.

The context includes the unchanged nine polygon vertices and both documented baseline endpoints, with a fixed 39-reference-pixel margin. The original institutional crop is 148 × 127 pixels. Exactly two registered views were inspected: the unchanged crop and an 888 × 381 diagnostic with integer pixel repetition, outline and baseline. No resizing notice appeared. The reference crop was retained for audit but not manually viewed. This adds two views to the previous fourteen Rosettes views, for sixteen total; it does not expose a new folio.

All 33 correctness fixtures passed. The independent audit reproduced the rational matrix composition, corner projection, crop bounds, overlay coordinates and 1,220,310 scalar pixel memberships. Estimated source transforms and their pixel-edge convention remain uncertain; exact arithmetic does not remove that uncertainty. Image decoding and overlay drawing libraries were shared, and the visual judgment has not been independently replicated.

Preparation outputs were bound before the numerical audit and views. Guarded preparation and audit took 5.05 and 3.03 seconds, with no physical storage events. E456's original keypoint-support refusal and E463's failed inclination interpretation remain unchanged. This one case does not validate all 47 annotation vectors. TRAIN only; no protected text, transcription labels, source changes, model training, GPU, cloud resources or publication.

Next qualify oriented image sampling against known coordinate patterns and wrong/clipped cases. Then separately assess whether the annotation source can support weak image/text pairs. Such pairs would be proposed readings, not a discovered alphabet or translation.

## Plain-language explanation

**Question.** Does the source's word-direction guide actually follow the writing?

**Approach.** We kept one previously selected example, checked every coordinate and image pixel, and inspected the original picture with and without the guide.

**Findings.** The guide roughly follows the writing in this example. This makes it a useful candidate for aligning a future image experiment.

**Limitations.** We still cannot say exactly where the word begins or ends, how it should be read, or whether every guide is reliable.

**Next step.** Test the alignment method on examples whose geometry is known before using it on manuscript words.

[Protocol](../experiments/E471_SAME_ID1_BASELINE_CONTEXT_VIEW_PROTOCOL.md), [observations](../data/metadata/E471_visual_observations_v1.json), [independent audit](../results/E471/v1/independent_baseline_display_audit.json).
''',encoding='utf8')
dump(Path('results/E471/retention_validation.json'),
     dict(status='pass_mechanics_coarse_baseline_only',id=1,manual_views=2,
          coarse_association='SUPPORTED',physical_word_or_direction_truth=False))
print(dict(sealed=seal('E471',report,
 'E471 fixed ID1 baseline roughly follows the writing band; exact word bounds and reading direction remain unknown. Two views, 33 fixtures and 1,220,310 pixel checks pass.',
 ['tools/E471_segment_display.py','tests/test_E471_segment_display.py'],
 'Fixed original-image baseline association; no physical word, glyph or language truth',bindings)))
