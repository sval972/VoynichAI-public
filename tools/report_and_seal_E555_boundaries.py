from pathlib import Path
from collections import Counter
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E555_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E555_output_binding.json')['bindings']};verify_bindings(bindings)
for tag in ['E555_SOURCEFREE_ORIGINAL_RECTANGLE_QUALIFICATION','E555_FIXED_ORIGINAL_RING_MEMBERSHIPS','E555_INDEPENDENT_ORIGINAL_BOUNDARY_AUDIT']:check_guard(tag)
s=load('results/E555/v1/summary.json');a=load('results/E555/v1/independent_original_boundary_audit.json');assert a['status']=='pass' and s['P1'] is True and s['P2'] is True and s['exact_rectangles']==s['rational_box_agreements']==23;counts=dict(Counter(r['membership'] for r in load('results/E555/v1/seed_original_region_memberships.json')));report='reports/E555_ORIGINAL_BOUNDARY_DIAGNOSTIC_REPORT.md';assert not Path(report).exists()
Path(report).write_text(f'''# E555 — The original annotation boundary does not resolve the uncertain seed

Both registered predictions pass. All 23 selected source rings are exact simple axis-aligned rectangles, and all 23 rational containing boxes agree with E530. The uncertain R seed for annotation 1607 is a full pixel square inside its original continuous rectangle: source pixel corner (1230, 808), core-relative corner (66, 59). It is not merely a pixel admitted by floor/ceiling rounding.

This rules out two specific processing explanations for that seed under the declared coordinate model: replacing a finer irregular polygon with its bounding rectangle, and admitting a pixel solely from the rounding fringe. There is no finer polygon boundary to restore in these selected records. It does not prove that the source annotation is wrong, that the seed belongs to a neighbor, or that the region denotes one primitive character. Its ink ownership remains UNKNOWN, as recorded before this test.

All 33 previously selected U/L/R seed memberships are retained: {counts}. Exact source-float rational values were used without decimal repair, coordinate fitting, clipping or masks. The H-minus-y coordinate model remains conditional on the qualified software/raster assumptions; this geometry result does not independently establish the annotator's intent. Nonrectangular or unsupported records would have remained unclassified rather than being repaired, but none occurred in this fixed set.

Ten source-free fixtures, 800 orientation/start presentations of 100 half-grid rectangles, and 1,600 unique rectangle/pixel cases passed before application. A half-unit-cell intersection-set oracle checks the latter without the production inequalities. The frozen native-metadata results were then independently checked against source canonical geometry using Cartesian corner sets and exact intersection area for 23 rings and 33 memberships. JSON/Fraction primitives are shared and disclosed; no production classifier or membership function was imported by that audit.

No new pixels, manual views, words, category names, writer labels, source versions, masks or seed changes were introduced. All records are already admitted TRAIN geometry. Storage guards are clean; CPU only, no network, GPU or Azure. Earlier E548 alignment uncertainty, E550 clean-box failure, E552 margin failure and E554 margin/seed-readiness failures remain unchanged.

## Plain-language explanation

**Question.** Did our crop accidentally add the ambiguous ink by turning a detailed boundary into a rectangle?

**Approach.** We checked the original saved boundaries and the exact pixel occupied by the uncertain seed. We did not look at new images or change the crop.

**Findings.** The original boundaries are already rectangles. The uncertain pixel is fully inside its original region, so restoring the original boundary would not remove it.

**Limitations.** A region can contain ink from several nearby shapes. Knowing that a pixel is inside a box does not tell us which shape it belongs to or what any character means.

**Next step.** Seek independent information about body parts and ink ownership, or retain multiple possibilities. Do not quietly shrink the box or move the seed to make the earlier test pass.
''',encoding='utf8')
dump(Path('results/E555/retention_validation.json'),dict(status='pass_original_boundary_metadata_scope',P1=True,P2=True,exact_rectangles=23,rational_box_agreements=23,seed_membership_counts=counts,R1607_fully_inside_original_region=True,new_manual_views=0,no_mask_reseed_or_ink_ownership_truth=True))
print(dict(sealed=seal('E555',report,'E555 all23originalrings are rectangles; all23 rational boxes agree; R1607 fully inside original region. Independent geometry audit rules out irregular-polygon/rounding-only explanation, not ink ownership or primitive units.', ['src/imaging/exact_annotation_rectangle.py','tests/test_exact_annotation_rectangle.py'],'Metadata-only original-boundary diagnostic; no pixel mask, seed ownership, character or semantic validation',bindings)))
