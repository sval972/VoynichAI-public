_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E358: whole-band analysis identifies clipped neighbouring ink

All four audited gates PASS. At thresholds 100, 130 and 160 with primary eight-neighbour connectivity, each extra retained piece in the q/y windows belongs to a whole-band component geometrically majority-owned by the immediately following r/z window. Each primary mask has 23 retained whole-band components, exactly one majority-owned by each of the 23 printed-symbol cells. This supports a boundary-fragment explanation for the E357 printed-window mismatch; E357's original counts and gates remain unchanged.

## Scope, method and complete outcomes

This was a registered diagnostic prompted by E357's already-observed edge pieces. It is not an independent discovery or a glyph-reading experiment. The unchanged public-domain LR038 provider preview, full symbol band [373,1155,1622,1243], 23 midpoint cells, thresholds, area filter and connectivities were frozen before processing. No new image view, download, adjusted boundary, threshold search, morphology, fitted key, native/protected text or source replacement occurred. [Protocol](../experiments/E358_printed_key_window_ownership_protocol.md).

The analysis joins ink only through the fixed connectivity rule across the full band. Every component retains its pixels, box, area and membership count in all 23 cells. Geometric ownership requires strictly more than half its pixels in one cell; ambiguous ownership remains unknown. Every old local component is lifted to the full-band coordinate system and matched to its unique containing component. All small pieces, boundary crossings and sensitivity outcomes are retained.

| Threshold | Connectivity | Retained whole-band components | Retained components per cell | Unowned retained | q/r and y/z fragment prediction |
|---|---:|---:|---|---:|---|
|100|8, primary|23|One in all 23|0|Both PASS|
|130|8, primary|23|One in all 23|0|Both PASS|
|160|8, primary|23|One in all 23|0|Both PASS|
|100|4, sensitivity|24|Two in c; one in other 22|0|Both PASS|
|130|4, sensitivity|23|One in all 23|0|Both PASS|
|160|4, sensitivity|23|One in all 23|0|Both PASS|

There is one qualifying right-edge piece for each of q/y at each setting. All six primary cases satisfy the registered neighbouring-owner prediction. The four-neighbour sensitivity exception is preserved: at threshold 100 the printed c cell owns two retained components. It prevents a connectivity-independent one-component-per-symbol claim. The complete ledgers preserve 357 whole-band components, 369 local-parent links and 70,408 foreground membership entries across six configurations. [Summary](../results/E358/v1/summary.json).

## Scientific audit and interpretation

Eight ownership fixtures pass, including strict majority, tied or absent majority, invalid geometry, unique local parent and nonmutation. Previously qualified E357 floodfill and independent row-run reconstruction match full partitions. A separate auditor calculates cell memberships by set intersections, reconstructs all local-parent links, verifies every component and hash, and checks the full summaries and gates without importing production ownership code. [Independent validation](../results/E358/v1/independent_validation.json).


The finding corrects an interpretation of approximate windows, not the old data. A printed component can cross an approximate cell boundary. Geometric majority ownership is useful for this strip but does not certify glyph anatomy, disconnected handwritten signs, abbreviation roles, sign equality, a Latin reading or transfer to Voynich. The historical handwritten counts and incomplete partitions remain unresolved. No source words or failed gates are rescored.

## Plain-language explanation

**Question.** Did two printed symbols really have extra pieces, or had our boxes accidentally included parts of their neighbours?

**Approach.** We analysed the entire printed row, then traced each piece from the old small boxes back to the larger connected shape it came from.

**Findings.** The extra pieces came from the next symbols. With our main settings, the full row contains one retained blob for each of its 23 printed symbols. One alternative setting splits a different symbol into two pieces.

**Limitations.** This is a clean printed alphabet. Handwriting is more complicated, and neither blob counts nor box ownership identify what a manuscript sign means.

**Next step.** Test whether horizontal gaps can separate candidate reading units without choosing boundaries to match a desired word. Preserve every candidate, sensitivity result and uncertain reference.
