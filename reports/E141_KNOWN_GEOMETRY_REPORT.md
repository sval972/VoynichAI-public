# E141: Known-script coordinates agree, but every line rectangle overlaps another

2026-10-02. [Protocol](../experiments/E141_known_geometry_protocol_v1.md), source frame, exact geometry, selection, crops, review, [verification](../results/E141/v1/validation.json).

## Source and primary result

The retained BiblIA sample1XML declares pixel coordinates and Page4063x4931, exactly matching the unchanged JPEG. All65line rectangles are positive and contained. All2,080line pairs were tested with exact rational coordinates. There are63positive-area overlaps involving every line, forming two connected components of33and32lines. The primary strict rectangle-isolation prediction fails, while source-frame correspondence passes.

Rectangle intersections mean shared image regions. They do not alone prove that target ink collides, that an annotation is wrong, or that an OCR method cannot handle the source. The eight fixed review crops show expected main text bands together with neighboring marks/stroke fragments. Exact glyph fidelity, ownership and functions of small marks remain unassigned.

The selection is original lines0,1,2,3 plus overlap-ranked24,25,55,56. Four of these were selected in E100; four add external source-region review. The whole original image was already exposed. No alternative crop was substituted, no scaling guessed and no content or coordinate corrected.

## Preserved annotation semantics and limits

The original line/String CONTENT spans, attributes and source hashes remain linked. E100established that String elements contain whole lines with internal spaces; E141does not convert them into word/character boxes. No text normalization, final-letter frequency statistic, historical glyph-fidelity claim or language comparison was performed. E083G3/G5remain unknown and the mixed-source policy is not upgraded.

The known script supplies a documentary/geometric control because it is already retained and linked, not evidence that Voynich is Hebrew. This one annotated page is not a representative benchmark or independent paleographic truth. Clean native or external glyph labels remain uncertified.

## Correctness, storage and next action

Thirty-five fixtures pass. Independent verification reconstructs65source boxes/span links,2,080pair intersections,63overlaps, component sizes, frozen selection and eight exact source-pixel crops; all9,142prior hashes pass. Exact fractions avoid silently rounding source coordinates. Pairwise-area sums are explicitly not union areas.

New PNG storage is16,785,059bytes, exceeding the under10MBestimate. The full-resolution overlay and exact crops/review account for it; all files are retained. This was a storage estimate, not a science-outcome repair. No new download, native text/image, GPU, Azure or long job occurred. Final26native test remains closed.

A limited structural inspection finds BASELINE attributes and Shape/Polygon tags in the source. Their coordinate values were not used for a polygon/mask result here. This is a concrete next source-annotation lead: audit whether original polygons can improve line support without a hand-tuned rectangular cutoff. [Next design](../experiments/E142_design_brief.md).

## Plain-language explanation

The annotation points to the right-sized picture, and all its line boxes stay inside the scan. But each box overlaps another line box. The selected strips show why a simple rectangle can contain extra handwriting.

This does not make the transcription wrong or the page useless. It means rectangles alone do not certify which marks belong to the intended line. We kept the original text, coordinates and uncertainty rather than editing them.

The source also provides more detailed outlines and baselines. Next we will check those original annotations. They may give a better way to separate neighboring writing, but they still will not prove every character reading or tell us the Voynich language.
