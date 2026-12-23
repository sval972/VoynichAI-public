# E827 — Source image sampling metadata at the two already examined pages

18 October 2026 local. Register before new analysis implementation or source parse.

## Plain-language question

E826 records four prototype forms but leaves joined word portions uncertain. Before
changing a picture's presentation, determine whether the existing216dpi render
reduces embedded source-image sampling or merely enlarges already limited images.
This checks an imaging dependency, not a word reading or an automatic higher-
resolution rescue. No direction of the actual result is predicted.

Exactly the existing E814 file, PDF16/31 only, metadata/graphics operators. Raw
67216752bytes/105pages/SHA256650f47ec6d81942beb35be55ea5a534ff7872601453a11d2d58843b450f4aced.
No source views, image/pixel extraction, rendering, OCR, text extraction, crop,
threshold, source swap, network, native/protected/dictionary body or extra page.
Graphics content streams may be decoded to interpret q/Q/cm/Do/Form placement;
never expose or use text-string operands as evidence. Do not decode Image streams.
Image get_data calls are guarded to refuse in both readers; library header/encoded
file reads are not claimed to be absent. No source pixel array is used or written.

## Independent metadata comparison

Use installed pypdf6.10.0 and pdfminer.six20251230, no new package/environment.
pdfimages.exe/PyMuPDF/pikepdf are unavailable at inspected runtime locations; do
not assert a nonexistent executable or independent visual witness. Read installed
PDFDevice/PDFPageInterpreter documentation before implementation (completed).

Producer: pypdf XObject/ContentStream traversal of the two pages, q/Q state,
affine cm composition, Image Do and nested Forms/resources/matrices. Retain image
object ID/generation, pixel width/height, bits/component, CTM and page frame.
Reference: separate pdfminer PDFPageInterpreter/PDFDevice.render_image callback,
no producer import, no raster/text device. Device reads image attributes and CTM.
Guard Image-stream get_data in both readers; test deliberate refusal on fixtures.

For CTM(a,b,c,d,e,f), image-axis lengths in points are hypot(a,b),hypot(c,d).
At UserUnit1 effective per-axis sampling is72*pixel_count/axis_length. Rotation
changes signs/orientation, not axis lengths. Require finite nonsingular transforms,
positive integer image dimensions, known object IDs and supported non-inline
Images. Preserve raw transforms; compare axis lengths/effective sampling, not
translation coordinates under different parser page conventions. Page boxes,
rotation and selected image width/height/bits/object identity must agree; per-axis
floating tolerance absolute1e-6 fixed before source. Preserve ordered occurrences,
including repeated images; do not assume every resource is drawn or one image
covers the page. Inline images, cycles, unknown resources/units/unsupported cases
close partial/UNKNOWN rather than being reconstructed or silently skipped.

Bounds: <=32drawn images/page, <=64Form invocations/page/depth8, <=1MiB decoded
non-image stream after decompression (not a hard decompression RAM cap). All
required source stages must end, raw receipts retained. Output JSON<=1MiB before
write; captured child pipes checked after return, not a live RAM cap.

P1 SOURCE_IMAGE_METADATA_RECONCILED only if both readers agree on supported
nonempty metadata for both pages; otherwise SOURCE_SAMPLING_PARTIAL_OR_UNKNOWN,
preserving partial outputs/errors. For each reconciled axis classify effective
sampling >216 as METADATA_SUGGESTS_DOWNSAMPLING, <216 as
METADATA_SUGGESTS_UPSAMPLING, equal within1e-6 as NOMINAL_SAMPLING_MATCH. Values near
216 and interpolation/source blur do not prove pixel equality or visual quality.
P0 scoped provenance only; P2 METADATA_ONLY_NO_SOURCE_VIEW; P3 physical encoder
NOT_READY. No legibility/ownership/pen-path, language/key/translation or witness-
independence claim. A result never authorizes a new render in this scope.

## History and qualification before data

Known-hash/page lookup ran before registration; manually review E820/E824/E825/
E826 records/reports/ledgers and preserve all closed scopes. Current oneacquisition/
50successful distinct/52attempted distinct/55events;16/31/98twice,4and19unread,
20rendered/unviewed,37–88unrendered. Unmatched old index is not first use. Copies2/
collation UNKNOWN, later file separate. This adds metadata parses, not visual events.

After registration commit, qualify independent affine/size/state/guard checks and
actual reader stages on synthetic105page PDFs. Fixed fixture truth: image100x100
placed72x72points gives100ppi;600x300placed144x72gives300ppi. Exercise rotated/
translated/nested-Form composition with noncommuting transforms, unused/repeated
resources, singular/unsupported refusal and image-decode traps. Four actual full
subprocess stages valid/nested/unsupported/tampered-output rejection, plus three
real owned success/failure/timeout controls end. Synthetic image bytes are fixture
construction only, never historical pixel observations. Preserve failures, freeze
all code/qualification/protocol/source bindings and selected package/runtime files
with a local commit before either actual source reader.

Actual producer/reference children<=30sec each, independent audit checks original
source bindings, metadata equality/statuses, child commands/PIDs/launch/end/return/
timeouts/raw-output digests and terminal guards. Never hash a live outer log.
Expected local CPU<2min/<10MiBnewdisk/<512MiBplannedRAM, not hard OS bound. All
artifacts/TEMP/cache in project. Disk154/NTFS140 stop notify/end-wait/no next stage.
No GPU/package/cloud/reset/push/publication/contact. Plain-language report,
exposure log/state/scoped seal/local commit; preserve raw/witnesses/uncertainty/
frozen results/holdouts/LFS/commit map. Goal ACTIVE toward29%, latest90%remaining.
