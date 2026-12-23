_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E757 — Positional-mark measurement on exposed printed ending controls

16 October2026, America/Chicago. REGISTERED before additional source views,
annotations, implementation, fixtures or component measurements.

## Question and relevance

Can an explicit pixel measurement retain detached-mark presence and relative
vertical position in the five known Roman ending examples already described in
E752? E756 shows that historical systems can use geometry, while complete medieval
rules remain missing. Linear transcript patterns are not direct positional
evidence. A later physical TRAIN pilot would need a qualified geometry instrument
and source-bound uncertain units; E757 qualifies only this small printed control.
This is a capability needed for that named evidence question, consistent with
E708's decision note. It is not another synthetic key/crib recovery demonstration.

Source: unchanged E752 PDFpage17, printed384, and its existing144dpi PNG
results/E752/v1/pages/page-17.png,3232×5186,
SHA256 5eff3a747697e84887f9ee1abc4f6a815df420d4a18ec9f906480ad4830057e5.
The PDF hash, original E752 protocol/results and all17 observations stay intact.
Use ALL five Roman rows: cla,cra,cima,cina,clac. First four are primed expected
detached dots progressing down/right/below the similar body; fifth is the printed
crossing-stroke case without a detached dot. These are endings, not whole words.
Greek groups remain uncertain and outside this instrument target, never deleted.

## Stages and exposure

1. Verify source/previous freeze hashes. View this full PNG once, original detail,
   noting any transport resize. No PDF acquisition/rerender, other page, OCR or
   enhancement. Same observer is already primed; no blind/held-out claim.
2. Annotate one whole-glyph rectangle per Roman row, with at least15sourcepixels
   margin around visible ink, excluding neighboring Latin labels. All five must
   be retained. Store integer source coordinates, body bounding-rectangle hint
   and expected modifier hint rectangle for rows1–4; row5 crossing description.
   Crop losslessly with source-to-view coordinates retained. Maximum one view of
   each of five crops, original detail. Maximum6newviews total. No iterative
   recrop/zoom/additional example. If a crop clips ink/includes inseparable label
   ink or localization is uncertain, P1 NOT_READY and STOP before measurements.
3. Freeze annotations/PNG bytes/observer qualifications before component code is
   implemented or run on them. Existing view knowledge is DEVELOPMENT exposure.
   Body/modifier hints serve only evaluation; never input to the component picker.
4. Implement source-free measurement and scientific checks below, freeze code and
   results before reading crop pixels numerically. Exact immutable crops; no
   resizing/denoising, learned threshold or manual component removal.
5. Measure all5 at primary128 and prespecified sensitivity64,192. Preserve every
   component/pixel origin, failure, extra component and denominator. Freeze outputs
   before independent audit. No native data/model/language or rule implementation.

## Fixed measurement and gates

Convert each lossless crop to Pillow L (if already L, unchanged). Ink is L<T for
T128primary,64/192secondary. Eight-neighbor components, with exact membership,
area, integer inclusive-exclusive bounding box and pixel-center centroid.
Largest-area component is body; area ties resolved by top row then left column.
Require body height>=20pixels. Detached-mark candidates are all other components
with4<=area<=0.20*body_area. Preserve other components, including ignored specks.
No selection among multiple candidates. Relative y=(dot_centroid_y-body_top)/
body_height; x analogously. Body rectangle is its connected-component box.

P1 annotation readiness: all five complete body/modifier/crossing regions visible,
with uncertainty recorded. This is one primed observer's control localization.
P2 primary: rows1–4 each have exactly one candidate, fully within their frozen
modifier hint rectangles; body bounding box has IoU>=0.5 with frozen body hint.
Row5 has zero candidates and body IoU>=0.5. Dot relative y strictly increases
rows1<2<3<4, and rows1–3 relative x>0.5. All requirements necessary. Otherwise
FAIL/NOT_READY; no best-threshold, cleaner-row, relabeling or boundary rescue.
P3 secondary: same complete P2 criteria at BOTH64and192. Any failure limits
readiness even if128passes. No statistical population accuracy or native accuracy.
Even P1–P3PASS qualifies only a printed-control measurement, not meaningful units,
historical equivalence, complete shorthand encoder or permission to open native
images/holdouts. Register a separate TRAIN-only physical question before that.

## Scientific correctness and independent verification

Before crop measurement, fixtures cover empty/allink/isolated/diagonal/contact
patterns, component ties, pixel-center centroids, exact threshold equality,
boundaries/coordinate translation and source immutability. Exhaust all65536binary
4×4patterns; compare exact partitions/areas/boxes/centroids with an independently
written connectivity implementation. Require complete agreement; no sampled claim.
An independent NumPy pixel audit checks all lossless crop values against source,
and a separate union-find or graph expansion implementation reconstructs actual
threshold masks, every component, body choice, candidate filters, normalized
coordinates and all gates without importing producer component code. Preserve
shared Pillow/NumPy assumptions. Human localization/sign readings cannot be
externally certified by these mechanical checks; disclose this limit explicitly.

Expected scientific checks under3minutes CPU/<250MiB RAM; measurements seconds,
new artifacts under10MiB. Notify before execution, supervise/checkpoint at5minutes
if qualification incomplete; do not measure until full qualification passes.
Unique storage guards for machine work; stop on Disk154/NTFS140. No long unattended
All artifacts/TEMP/cache inside project. Documentary/known-script TRAIN development,
not pristine future evaluation. No native/DCS/CATMuS/validation/test/globaldictionary
body. Plain-language report, failed versions/results preserved, local useful commit,
project-state update at milestone. Current account20%stop target remains active.
