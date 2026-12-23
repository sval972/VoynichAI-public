from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
bindings={}
for s in ['data/metadata/E568_preregistration.json','data/metadata/E568_header_output_freeze.json','data/metadata/E568_acquisition_binding.json','data/metadata/E568_acquisition_output_freeze.json','data/metadata/E568_geometry_binding.json','data/metadata/E568_geometry_output_freeze.json','data/metadata/E568_local_binding.json','data/metadata/E568_local_output_freeze.json','data/metadata/E568_view_binding.json','data/metadata/E568_view_output_freeze.json','data/metadata/E568_observation_freeze.json']:bindings.update(load(s)['bindings'])
verify_bindings(bindings)
for tag in ['E568_TWO_FIXED_PREFIX_REQUESTS','E568_QUALIFIED_PREFIX_METADATA','E568_INDEPENDENT_TWO_PREFIX_AUDIT','E568_TWO_RAW_FILES_CHECKPOINTED_ACQUISITION','E568_INDEPENDENT_TWO_FULL_SOURCE_AUDIT','E568_TWO_FIXED_NATIVE_FRAME_GEOMETRY','E568_INDEPENDENT_TWO_NATIVE_GEOMETRY_AUDIT','E568_EXACT_PRIMARY_FRAME_LOCAL_SUPPORT','E568_INDEPENDENT_PRIMARY_LOCAL_SUPPORT_AUDIT','E568_PREPARE_TWO_FIXED_BAND_SHEETS','E568_INDEPENDENT_FIXED_BAND_VIEW_AUDIT']:check_guard(tag)
assert load('results/E568/independent_view_audit.json')['status']=='pass_fixed_band_crop_display_and_placeholder';header=load('results/E568/header_readiness.json');acq=load('results/E568/independent_acquisition_audit.json');geo=load('results/E568/geometry/summary.json');local=load('results/E568/local_support.json');obs=load('data/metadata/E568_manual_observations.json');assert header['P1'] and acq['P2'] and not geo['P3'] and not local['P4'] and obs['optical_extension_closed_without_replacement'];report='reports/E568_TWO_ADDITIONAL_RAW_LABELS_REPORT.md';assert not Path(report).exists();Path(report).write_text('''# E568 — One additional raw label qualifies; the optical extension closes with physical ambiguity

The two fixed source labels were tested without replacement. Both technical headers and complete byte acquisitions pass (P1/P2). The joint geometry and local-readiness predictions fail (P3/P4), because `MB940IR_012` does not pass the unchanged global matcher. Only `MB365UV_007` qualifies for a local crop. Its two fixed comparisons with the existing `MB450RB_001` reference show the same coarse body and no clear upper-to-lower joining path in either displayed condition. Physical connection remains **UNKNOWN**. No character, pen-lift, chemical-material, wavelength-calibration or translation claim follows.

| Literal source label | Header/bytes | Global geometry | Local support at 1603 | Manual appearance |
|---|---|---|---|---|
| MB365UV_007 | Pass | Pass | Pass | Same body; no clear joining path |
| MB940IR_012 | Pass | Refused | Not evaluated | Not viewed; blank labeled placeholder |

The new files contain 100,298,989 and 100,298,992 bytes, respectively. Their distinct lengths and exact source IDs remain. Two prefix requests and 24 conditional full-range requests completed, with no retry. The notified transfer took about 54 seconds; each 8 MiB-or-shorter checkpoint, receipt and raw file remains. Independent byte reconstruction, full hashes, conditional resource headers and saved-prefix agreement pass. The new local checksums are integrity identifiers, not external published checksum certification. Native files are local and Git-ignored.

For `MB365UV_007`, 1,438 mutual correspondences give 767 fit inliers and 666 separate checks. Check median/p95 are 0.111489/0.379280 working pixels, with maximum 109.374808 retained. Fit/check support spans seven/eight grid cells. For `MB940IR_012`, 238 mutual correspondences produce a small median 0.060810 but p95 55.403526, with only five fit-inlier cells and three check cells. It fails both coverage requirements and p95. No point was discarded, model changed, threshold relaxed or replacement file chosen.

The admitted label has 33 local checks spanning three quadrants, p95 0.737020 and maximum 0.780677 original Yale pixels. Predictions and observed reference points were expressed through the exact frozen Yale map, retaining the original radius/count/quadrant/error rules. Context/core bounds were frozen before crop preparation. No approximate scale conversion, new local fit or affine resampling.

The context and core sheets are 2,397 × 439 and 1,002 × 310 pixels. They use the already fixed per-band full-frame intervals, native uint16 crops, exact clockwise quarter-turns and declared nearest repeats. The refused label has a blank placeholder, not a data panel. Two manual views exhausted the budget. One primed nonexpert observer judged the admitted images similar; they are **not counted as independent physical replications**. No reverse/facing-page controls or material calibration was supplied. Low visibility cannot prove absent ink.

Stage-specific code/input/output bindings preceded dependent work. Header/layout, range, geometry, exact frame reexpression and display fixtures pass. Independent audits checked full raw samples against Pillow, histogram versus partition tone limits, inherited exact OpenCV array replay and separate scalar geometry/local membership/quantile/inverse calculations. The final display audit checks 656,488 crop-pixel comparisons and every rotation/repeat/panel, including the blank placeholder. Shared Pillow/OpenCV primitives are disclosed. All physical disk guards are clean. Only f1r/TRAIN was used; no protected page, GPU, Azure, contact, publication or reset.

Optical photography: The Lazarus Project and The Chester F. Carlson Center for Imaging Science at Rochester Institute of Technology; Beinecke Rare Book & Manuscript Library, MS 408, f1r. The author-linked source and processing cautions are retained in E560 and LR062. Literal band codes are source labels; exact physical wavelengths and comparable reflectance were not established.

This extension is **closed at its planned two labels**, irrespective of the incomplete physical conclusion. Earlier E552/E554 failures, E566 coverage failures and E567 observation remain unchanged. Next: inspect existing decoder/encoder definitions, then qualify known-source controls that can carry uncertain unit boundaries. No new model family or native reading is adopted by this report.

## Plain-language explanation

**Question.** Do two additional listed optical files help clarify the same ambiguous mark?

**Approach.** We checked both original files and their image alignment before allowing a closer view. One failed alignment and stayed unviewed. We compared the passing one with the existing picture using fixed display rules.

**Findings.** The passing view looks similar and still shows no clear joining path. The other file failed the required geometry checks. Those failures remain part of the result.

**Limitations.** We cannot conclude that a faint connector is physically absent or that the oval is a separate character. Similar photographs are not independent proof, and no meaning has been decoded.

**Next step.** Stop adding optical variants in this branch and test decoding methods on known material while allowing uncertainty about how marks combine into writing units.
''',encoding='utf8');dump(Path('results/E568/retention_validation.json'),dict(status='pass_scoped_integrity_with_joint_geometry_failures_retained',P1=True,P2=True,P3=False,P4=False,P5='DESCRIPTIVE_NO_CLEAR_PATH_IN_TWO_ADMITTED_DISPLAYS',physical_connection='UNKNOWN',IR_crop_unviewed=True,manual_views=2,optical_extension_closed=True,no_replacement_or_fitted_rescue=True));extras=['src/imaging/reference_frame_reexpression.py','tests/test_reference_frame_reexpression.py','src/imaging/fixed_band_sheet.py','tests/test_fixed_band_sheet.py']+[s.as_posix() for s in Path('literature/raw/E568').rglob('*') if s.is_file()];print(dict(sealed=seal('E568',report,'E568 two additional labels close: headers/bytes pass; UV-label geometry/local pass, IR-label global fails and crop stays unviewed. Two admitted displays show no clear path; physical connection UNKNOWN. All audits pass, no replacement; resume unit-uncertain known controls.',extras,'Bounded selected-TRAIN optical visibility extension with global/local failures and physical uncertainty retained',bindings)))
