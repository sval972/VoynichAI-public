from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
bindings={}
for s in ['data/metadata/E565_preregistration.json','data/metadata/E565_output_freeze.json']:bindings.update(load(s)['bindings'])
verify_bindings(bindings);check_guard('E565_ANNOTATION_TO_PRIMARY_FRAME_PAIR');check_guard('E565_INDEPENDENT_ANNOTATION_FRAME_AUDIT');m=load('results/E565/v1/metrics.json');a=load('results/E565/v1/independent_frame_registration_audit.json');assert a['status']=='pass' and a['candidate_geometry_accepted'];frames=load('results/E565/v1/working_frames.json');prior=load('results/E547/native_pair/pair_comparison.json');assert frames[0]['decoded_RGB_pixel_bytes_sha256']==prior['TIFF_decoded_SHA256'] and frames[1]['decoded_RGB_pixel_bytes_sha256']==prior['primary_decoded_SHA256'];report='reports/E565_ANNOTATION_FILE_TO_PRIMARY_FRAME_REPORT.md';assert not Path(report).exists();Path(report).write_text('''# E565 — Annotation base frame and primary Yale frame have a checked near-identity relation

P1/P2 pass. The unchanged matcher finds2,548mutual pairs:1,176fit pairs/allinliers and1,372separate checks, with eight grid cells in each role. Check median0.038802/p95=0.134900working pixels; cyclic wrong-pair median gap329.497589exceeds20. Source and target decoded pixel hashes agree with the earlier E547 records. The original source remains a seven-level TIFF; the unchanged metadata policy accepts baseframe0, and no other main-IFD/SubIFD pixels were decoded.

The maximum check residual is598.290456working pixels and remains. A close typical fit does not excuse isolated mismatches. The dimension-only baseline median0.037416/p95=0.134231is slightly smaller than fitted residuals, so there is no claim that the fit improves the baseline or establishes an exact identity. The fitted full-precision candidate remains the declared mapping for the next bounded chain check.

Twelve unchanged fixtures pass. Fit arrays were saved before checks, complete outputs before audit. Independent working-pixel reproduction,13sharedOpenCV array replays and2,548scalar geometry/gate/quantile/baseline/composition checks pass. No new parameters, tone adjustment, region selection, manual view or annotation transfer. Both physical disk guards are clean, roughly7and5seconds. These files are f1r/TRAIN; no protected text or image page was opened.

This supplies the second candidate link needed to relate annotation coordinates to the raw optical frame through Yale. It does not settle H−y coordinate author intent, ink ownership or primitive units. The old identity/limited-photographic results and failures remain unchanged.

## Plain-language explanation

**Question.** Can we connect the picture used for our annotation boxes to the Yale picture used by the optical match?

**Approach.** We matched those two existing files separately with the same tested settings and checked details outside the fit.

**Findings.** Their typical alignment is extremely close, and the earlier pixel records agree. We now have both candidate links in the coordinate chain.

**Limitations.** A few matching details are badly wrong. We still must check accuracy near each tiny mark, and matching boxes does not establish that a box contains one character.

**Next step.** Inspect fixed local geometric neighborhoods around all three original ambiguous marks, preserving every check and any failure. Use the result only to decide whether corresponding optical contexts can be located reliably enough for a later view.
''',encoding='utf8');dump(Path('results/E565/retention_validation.json'),dict(status='pass_annotation_to_primary_geometry_not_local_truth',P1=True,P2=True,prior_exact_decoded_hashes_agree=True,max_outlier_preserved=True,manual_views=0,no_crop_transfer=True));print(dict(sealed=seal('E565',report,'E565 annotation TIFF frame0/Yale relation passes;1372checks median0.038802/p95=0.134900, max598.290456retained. Prior decoded hashes agree; local accuracy and coordinate intent unresolved, no views/crop transfer.',[],'TRAIN annotation-raster/primary frame link without local unit or coordinate-intent truth',bindings)))
