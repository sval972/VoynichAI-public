_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can a masked inscription on f88r be assigned by an ink attachment?

**Decision, 2 December 2026.** The independent reader passed all eight controls. On the manuscript photograph, I could not verify a full second-row mask that both hides every inscription and preserves the disputed junctions. The ownership check stops at image preparation. Item 8 remains a picture-level candidate with two neighboring competitors and zero newly verified inscription links. This leaves open what a sufficiently documented mask or an independent contemporary reference could show.

## What the reader could recover

The published *Plant Anatomy* has a separate numbered legend. Removing the numeral paths changed 2,941 pixels. Every changed pixel had white background beneath it, and all ink outside the numeral zones survived. A rectangle around each numeral would instead change 57 additional pixels. In a fresh offline session, the reader followed the three unlabelled arrows in the correct directions. The largest coordinate error was two pixels against the frozen twelve-pixel tolerance.

| Arrow destination | Frozen tip | Marked tip |
|---|---|---|
| Terminal bud | (490, 64) | (491, 63) |
| Blade | (220, 158) | (222, 157) |
| Root hairs | (698, 517) | (697, 517) |


## What fails on the photograph

The f88r census has fifteen inscription locators. Six fall between the two surrounding prose blocks in ordinal position, and the earlier packet has four approximate label windows there. These ordinals alone cannot attach an inscription to a plant. The eligible side's Ryan Allen archive has 126 geometrically mapped words in sixteen prose loci and **zero of the six intervening label loci**. Its page record and the locally archived Yale photograph agree in dimensions (2,714 × 3,735) and SHA-256. The original Voynichese Project documentation describes word-area rectangles. The catalogue supplies four numbered plants in row two. None of these records supplies a stroke-level division of the caption ink from the artwork in the disputed region. [Source and split check](F88_PETERSEN_DRAWING_SOURCE.md) · [Glyph map](https://ryanallen.com/voynich/glyph-map.html) · [Word-area documentation](https://github.com/voynichese/voynichese/blob/3d974a67035ed57b8c5d05d737e68f0afe565ea0/DataSets.md#spatial-bindings) · [Yale canvas](https://collections.library.yale.edu/manifests/oid/2002046/canvas/1037112)

I inspected a blurred whole-row layout, component boxes, obscured site borders and a 15-by-15-pixel crop of the candidate junction. I checked two ways to conceal the writing.

- **Covering the old window removes drawing ink.** At the window conventionally called f88r.16, 2,006 pixels of a connected 19,210-pixel green leaf region fall inside the rectangle. The colored contour continues outside it. Even a correctly placed rectangle would create an artificial break there.
- **Preserving colored ink leaves the brown strokes unresolved.** At the old f88r.15 window I compared masks based on connected strokes, using only the photograph. A light smoothing at full resolution suppresses paper grain. In a local region excluding the surrounding prose, the same central cluster either joins the illustrated band below or ends within the label window. At local contrast greater than 17 the component has 48,864 pixels and reaches y = 1,768. At greater than 18 the central component has 2,334 pixels and ends at y = 1,333. A single pixel at **(1,458, 1,286)** bridges that cluster to a separate component extending into the drawing under eight-neighbor connectivity. Its immediate neighborhood has local contrast values from 5 to 21. An independent flood fill recovered both branches. Coordinates here refer to the original Yale JPEG, origin upper left.

Erasing the connected region at the lower cutoff suppresses part of the illustration. Retaining it leaves 1,498 pixels in the central inscription area at issue. Cutting it at the higher cutoff makes the separation depend on the chosen cutoff. Inspection of the small photographic patch supplied no independent distinction between pale stroke and paper texture there. The computed bridge is evidence that the **mask changes the available trace**. It cannot establish that a scribe drew a leader. Distances, the cut edge and left-to-right order cannot resolve the alternatives. I could not certify a partial mask that keeps the relevant strokes visible while hiding all readable glyphs across the row. The two label locators without old windows add a separate completeness uncertainty. Source digests, windows and pixel counts · Mask check · [Independent flood-fill replay](../tools/audit_row_attachment_mask.py)

**Exposure and next decision.** The historical reader received controls only. The producer viewed obscured f88r geometry and incidentally encountered one earlier primed reading for f88r.13 in the E722 code. That spelling was excluded from mask construction and grading. No native words were compared. No native reader packet was dispatched. A reviewed annotation distinguishing inscription and illustration strokes at the candidate junction, with adequate coverage for every competing inscription, would permit another mask assessment. An independently located documentary assignment that excludes both neighbors could address ownership directly. The Basel coverage decision and two-pair requirement still stand. [Basel decision](BASEL_1484_OPENING_WORD_DECISION.md)
