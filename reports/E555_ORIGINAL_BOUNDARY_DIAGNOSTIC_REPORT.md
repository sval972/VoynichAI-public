# E555 — The original annotation boundary does not resolve the uncertain seed

Both registered predictions pass. All 23 selected source rings are exact simple axis-aligned rectangles, and all 23 rational containing boxes agree with E530. The uncertain R seed for annotation 1607 is a full pixel square inside its original continuous rectangle: source pixel corner (1230, 808), core-relative corner (66, 59). It is not merely a pixel admitted by floor/ceiling rounding.

This rules out two specific processing explanations for that seed under the declared coordinate model: replacing a finer irregular polygon with its bounding rectangle, and admitting a pixel solely from the rounding fringe. There is no finer polygon boundary to restore in these selected records. It does not prove that the source annotation is wrong, that the seed belongs to a neighbor, or that the region denotes one primitive character. Its ink ownership remains UNKNOWN, as recorded before this test.

All 33 previously selected U/L/R seed memberships are retained: {'FULL_PIXEL_CONTAINMENT': 33}. Exact source-float rational values were used without decimal repair, coordinate fitting, clipping or masks. The H-minus-y coordinate model remains conditional on the qualified software/raster assumptions; this geometry result does not independently establish the annotator's intent. Nonrectangular or unsupported records would have remained unclassified rather than being repaired, but none occurred in this fixed set.

Ten source-free fixtures, 800 orientation/start presentations of 100 half-grid rectangles, and 1,600 unique rectangle/pixel cases passed before application. A half-unit-cell intersection-set oracle checks the latter without the production inequalities. The frozen native-metadata results were then independently checked against source canonical geometry using Cartesian corner sets and exact intersection area for 23 rings and 33 memberships. JSON/Fraction primitives are shared and disclosed; no production classifier or membership function was imported by that audit.

No new pixels, manual views, words, category names, writer labels, source versions, masks or seed changes were introduced. All records are already admitted TRAIN geometry. Storage guards are clean; CPU only, no network, GPU or Azure. Earlier E548 alignment uncertainty, E550 clean-box failure, E552 margin failure and E554 margin/seed-readiness failures remain unchanged.

## Plain-language explanation

**Question.** Did our crop accidentally add the ambiguous ink by turning a detailed boundary into a rectangle?

**Approach.** We checked the original saved boundaries and the exact pixel occupied by the uncertain seed. We did not look at new images or change the crop.

**Findings.** The original boundaries are already rectangles. The uncertain pixel is fully inside its original region, so restoring the original boundary would not remove it.

**Limitations.** A region can contain ink from several nearby shapes. Knowing that a pixel is inside a box does not tell us which shape it belongs to or what any character means.

**Next step.** Seek independent information about body parts and ink ownership, or retain multiple possibilities. Do not quietly shrink the box or move the seed to make the earlier test pass.
