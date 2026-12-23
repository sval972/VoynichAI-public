# E357: connected-ink counts do not supply reliable reading units

All four registered operational gates PASS. Four of six source-certified historical reference words have filtered component counts unequal to expanded letter length at every fixed primary threshold. Two printed key windows also disagree with one-unit counts throughout. These are findings about approximate windows and thresholded connected ink, not certified glyph anatomy, abbreviations or a decipherment.

## Frozen analysis and complete outcomes

All23printed-key windows, seven historical gap-group windows and two background controls were retained. Thresholds100/130/160 and primary8/sensitivity4-neighbour connectivity were fixed before counts. Every component's pixels, area and box are retained, including small components; the displayed operational count uses the unchanged area>=12filter. Word7has no certified reference length and remains included with NULL comparison. [Protocol](../experiments/E357_historical_connected_component_protocol.md).

| Historical group | Certified expanded reference length | Primary filtered count at100 | At130 | At160 | Mismatch at all three |
|---|---:|---:|---:|---:|---|
|1|7|36|19|38|Yes|
|2|2|3|2|5|No|
|3|9|26|17|22|Yes|
|4|5|21|7|10|Yes|
|5|6|17|6|11|No|
|6|6|24|9|26|Yes|
|7|Unknown|22|13|18|Not assessed|

The counts include ink fragmentation, speckling, separate marks, possible neighboring material and window effects. A numerical match at the middle threshold does not identify correct units; no threshold is selected for reading. Expanded editorial letter length is not historical sign count, particularly with possible abbreviation. The old source words remain untouched; the six certified lengths come from E355's explicitly corrected candidate, with single-observer limitations.

In the printed reference,21windows have count1 at all three primary thresholds; q and y windows have count2 throughout. Both background windows have filtered count0 under all six threshold/connectivity settings. Blank controls do not establish zero noise in the text windows. All4-neighbour sensitivity counts, raw components and small-component counts remain in the exact ledger; they were not substituted for primary results. [Full count ledger](../results/E357/v1/counts.json).

## Interpretation and boundary caution

G3PASS refers only to a mismatch between operational counts and expanded word lengths. It does not identify which blob is a letter, which stroke is an abbreviation, or whether an editor expanded a word correctly. G4PASS refers to printed-window counts, not a proof that the q/y glyphs have two intrinsic pieces.

An explicitly exploratory post-outcome inspection of stored component boxes, with no new image view, found each q/yextra t130/c8component at the right window edge: q29pixels versus its main511; y24versus592. The extra boxes reach the respective widths52/50. This permits a neighboring-symbol/boundary-contamination explanation. It is not certified ownership or an after-result exclusion. Keep the original G4PASS and every component; a separate whole-strip ownership test is required. Exploratory note.

The images, boxes, reference words and key were already exposed and primed. Midpoint key boxes and historical group boxes are approximate windows. No automatic count is called a glyph count, no word is fitted, no complete unit partition is claimed, and nothing transfers to Voynich. A printed key's form inventory and historical handwriting variability remain distinct.

## Scientific audit and gates

Ten fixtures PASS. Production floodfill and independent row-run union-find agree on all131,072cases from every4×4binary mask under both connectivities, including exact pixel partitions/areas/boxes, border behavior and small components. Independent scalar arithmetic agrees on1331declaredRGBcases. Exhaustive checkpoints and rolling digest are retained before historical counts.

For all192source-window/threshold/connectivity records, the independent route reconstructs2737components and350,342foreground pixel-membership entries exactly, along with grayscale/mask hashes and count comparisons. This is arithmetic replication, not independent handwriting or source-word validation. All sources remain unchanged; unknown reference and noise records retained.

| Gate | Result | Scope |
|---|---|---|
|G1sources/windows/raw-noise retention|PASS|Frozen images and all windows kept|
|G2fixtures/exhaustive independent arithmetic|PASS|Connected-ink implementation verified|
|G3robust historical word/count mismatch|PASS|Groups1/3/4/6under fixed primary settings|
|G4robust printed-window count not1|PASS|q/ywindows; ownership not established|

Qualification10.93seconds, source counts3.42seconds, independent source audit3.29seconds; guarded workers13.04/4.98/4.97seconds, clean completion/no storage faults. About192small exact-result records; no large training run, new image view/download, source normalization, protected/native access, GPU/Azure/contact/publication/reset.

## Plain-language explanation

**Question.** Can a computer count separate ink blobs and treat them as characters?

**Approach.** We checked a simple blob detector thoroughly, then ran fixed settings on every selected historical word and printed alphabet window, preserving noise and uncertainty.

**Findings.** Blob counts usually differ from expanded word lengths. Even two printed alphabet windows contain extra blobs, possibly pieces of neighbouring symbols caught by our approximate boxes.

**Limitations.** A blob can be a letter fragment, a separate mark or noise. These counts do not decode anything, and matching a word's length does not prove the segmentation is right.

**Next step.** Test the window-boundary explanation using the whole printed row before building a reader that relies on isolated components. Preserve the original mismatch results.
