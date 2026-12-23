# E142: Source contours are valid but still overlap

2026-10-02. [Frozen protocol](../experiments/E142_known_polygons_protocol_v1.md), source geometry, summary, pair intersections, review, [verification](../results/E142/v1/validation.json).

## Findings

All 65 source lines provide one parsed, simple, nondegenerate polygon contained in the declared rectangle and the 4063x4931 JPEG frame. Exact source coordinates and baseline strings are preserved. Computational handling of duplicate/closing zero edges is logged separately from raw vertices; no contours were corrected.

Every one of the 63 rectangle-overlap candidates also has positive polygon-mask intersection. The source-support prediction of zero shared pixels fails. Summed mask area is 5,243,254 pixels; union support is 5,187,828; 55,426 pixels have multiple memberships, with maximum coverage two. These counts describe annotation support, not assignment of actual ink to a line or a glyph.

All 65 baselines parse. Of 527 vertices, 462 lie inside or on the polygon; every baseline has exactly one vertex outside. Containment was checked for vertices, not entire segments. For example, line 0 has a last baseline x coordinate of 2976 beyond its polygon's maximum x of 2973. This source extent mismatch is retained; no offset, clipping or baseline repair is inferred.

The fixed eight display regions show that contours remove substantial surrounding material, while small marks, clipping and ownership remain uncertain. This is review by an already primed assistant, not an independent paleographic reading. A valid source contour does not certify a glyph label.

## Correctness and limits

Forty fixtures pass. An independent verifier reconstructs all 65 masks with point-ray parity rather than the generator's sorted span filling, compares all 8,042,076 crop pixels, recomputes the 63 intersections and full-image coverage, checks source/baseline links and verifies 9,182 prior hashes. All preflight caps pass: 271,273 edge checks and 21,107 vector pair checks. Extraction took about four seconds locally. No GPU, Azure, new source or native data was used; the final 26 native test groups remain closed.

The source text, editorial markup, unknown historical allograph policy and mixed-source rights gate remain unchanged. This is one already exposed annotated page. A qualified line-transcription benchmark can still be useful, provided overlapping annotations stay in the same development group and exported text is not promoted to physical character truth. No word boxes, sound values, final-form frequencies or language ranking were produced.

[Next design](../experiments/E143_design_brief.md).

## Plain-language explanation

We checked the detailed outlines supplied with a known-script page. They are mathematically valid and match the picture. They help remove surrounding material, but neighboring outlines still overlap. Some baseline endpoints also extend outside their outlines.

This means the page can help us test software, but its annotations are not perfect answers to which tiny marks belong to each letter. We kept those limitations rather than fixing the source to fit our expectations.

Next we will prepare a cautious line-reading benchmark. Overlapping lines will stay together so the same pixels cannot appear on both sides of a development split. Any resulting score will measure agreement with the supplied text, not decipherment of Voynich.
