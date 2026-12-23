from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
bindings={}
for path in ['data/metadata/E567_preregistration.json','data/metadata/E567_mapped_bound_freeze.json','data/metadata/E567_prepared_output_freeze.json','data/metadata/E567_observation_freeze.json']:bindings.update(load(path)['bindings'])
verify_bindings(bindings)
for tag in ['E567_QUALIFIED_MAPPED_BOUNDS','E567_PREPARE_FIXED_OPTICAL_VIEWS','E567_INDEPENDENT_RAW_CROP_DISPLAY_AUDIT']:check_guard(tag)
obs=load('data/metadata/E567_manual_observations.json');audit=load('results/E567/independent_crop_display_audit.json');assert audit['status']=='pass_scoped_mapped_crop_and_fixed_display';inventory=load('results/E567/v1/prepared_inventory.json');table='\n'.join('| '+r['kind']+' | '+str(r['raw_dimensions'][0])+' × '+str(r['raw_dimensions'][1])+' | '+str(r['pixels_at_or_below_low'])+' | '+str(r['pixels_at_or_above_high'])+' |' for r in inventory['rows']);report='reports/E567_SUPPORTED_1603_OPTICAL_CONTEXT_VIEW_REPORT.md';assert not Path(report).exists();Path(report).write_text(f'''# E567 — Optical appearance is clearer, but the physical connector remains unknown

The two fixed views of mark 1603 show coarsely corresponding bodies and surrounding writing: P1 observer judgment **YES**. The optical display makes the upper oval and lower strokes substantially darker than the ordinary annotation photograph. P2 appearance judgment is **NO_CLEAR_VISIBLE_PATH_AT_THIS_BAND_DISPLAY** between the upper oval and lower bar/body. Physical continuity remains **UNKNOWN**. Paper texture, weak material, sampling and display conversion prevent an absence claim. No pen lift, stroke order, primitive character count, language or reading follows.

This is one selected TRAIN example assessed by one primed nonexpert observer. Its source category and the earlier failed metric were already known. Only 1603 passed both fixed local support checks; 1601 and 1602 coverage failures and both E566 universal failures remain. E552's original low-margin failure at 1603 is unchanged. This study did not refit or rerun that diagnostic to seek a pass.

The original E550 context/core boxes and E566 composed matrix were frozen before crop preparation. Mapped optical containing boxes are [4451, 4740, 4846, 5518] for context and [4582, 5051, 4714, 5207] for core. Raw uint16 arrays remain in native orientation. The display uses the already frozen full-frame interval, an exact clockwise quarter-turn and declared integer nearest repeats. No new local contrast, threshold, mask, overlay, affine resampling, shifted box or extra view. The two sheets are 1638 × 470 and 668 × 328 pixels, requested at original tool detail with no apparent additional scaling. The two-view budget is exhausted.

| Crop | Raw optical dimensions | Pixels at/below display low | Pixels at/above display high |
|---|---:|---:|---:|
{table}

The displayed view is not calibrated reflectance, and qualitative visibility is not recognition accuracy. The oval's internal material or fill/loop interpretation is unresolved. A lack of a clear displayed path is compatible with a connector too faint to observe. No chemical ink identification or comparison across illumination bands was performed.

Ten source-free mapping/display fixtures pass. Prepared pixels were frozen before viewing; observations before audit. Independent checks agree on scalar mapped corners/enclosing bounds, 327,902 native optical crop samples against Pillow, fixed interval arithmetic, lossless source copies, exact rotation/repeats and all panel placements. Shared Pillow decoding/rotation are disclosed. All physical disk guards are clean; no new network, protected page, GPU or Azure use.

Optical photography: The Lazarus Project and The Chester F. Carlson Center for Imaging Science at Rochester Institute of Technology; Beinecke Rare Book & Manuscript Library, MS 408, f1r. The [author-linked collection](https://drive.google.com/drive/folders/1mNQGKQDSCR4M_c2M2JrsU5soghvYwMig) and its instructions are preserved in E560. Ordinary annotation-source bytes and provenance remain in E545/E550. Sources and raw pixels were not replaced by the display derivatives.

## Plain-language explanation

**Question.** Does a different photograph help us see whether the small upper oval joins the writing below it?

**Approach.** We used the one mark whose nearby picture alignment passed both checks. We compared two fixed views and kept the original high-bit-depth pixels separate from the displayed pictures.

**Findings.** The optical photograph makes the marks easier to see. I do not see a clear joining path in this particular display.

**Limitations.** A faint line could still be present. One picture and one observer cannot prove that the oval is a separate character, or tell us what it means. The earlier numerical failure stays on record.

**Next step.** Review the primary imaging analysis and what additional raw bands could distinguish, then register a small comparison only if it adds a clear test. Keep physical connection and writing-unit interpretations uncertain until stronger evidence can discriminate them.
''',encoding='utf8');dump(Path('results/E567/retention_validation.json'),dict(status='pass_scoped_optical_crop_integrity_appearance_not_physical_truth',P1=obs['P1_coarse_same_body_compatibility'],P2=obs['P2_visible_upper_body_connector'],physical_connection='UNKNOWN',manual_views=2,view_budget_exhausted=True,old_failures_unchanged=True));extras=['src/imaging/mapped_context_view.py','tests/test_mapped_context_view.py'];print(dict(sealed=seal('E567',report,'E567 two fixed 1603 views: coarse correspondence YES; no clear upper/body joining path in this single optical display, physical connection UNKNOWN. 327,902 crop samples/display operations audited; old failures retained, view budget exhausted.',extras,'One selected TRAIN optical appearance comparison, not physical unit or translation proof',bindings)))
