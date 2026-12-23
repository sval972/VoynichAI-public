# E827 — Embedded image grids are nominally 800ppi; prior copies used 216dpi

18 October 2026 local. Registration `d431e2027`; qualified freeze `e89f09e71` preceded either actual source reader. CLOSED; metadata reconciled, no new source view.

## Plain-language explanation

**Question.** Did the small reading copies discard source sampling, or were we already looking at enlarged low-resolution source images?

**Approach.** Two different installed PDF readers independently inspected image dimensions and placement on the two already examined pages. They used metadata and graphics operators, with image-stream decoding forbidden. No page image or text string was extracted or viewed.

**Finding.** Both readers agree that each page draws two image objects, with grids placed at approximately800pixels per inch. The previous fullpage reading copies were rendered at216dpi. Their raster sampling was therefore substantially below the embedded grids' nominal placement sampling. This supplies a reason to consider a separately registered presentation experiment; it does not show that all those source pixels contain useful original detail.

**Limitations.** An embedded grid may itself contain blur, compression or earlier resampling. Metadata does not certify scanner resolution, legibility, ink ownership or a pen path. The two image draws per page are not two independent witnesses or proof of the catalogue's `copies:2`; layering/copy relationships were not investigated. No further render or reading happened in this scope. E826's uncertain word joins and all earlier results remain unchanged.

**Next step.** Separately register one fixed fullpage400dpi presentation of the same two pages, with original216dpi files preserved, two known development repeats disclosed, bounded geometry/resources and no escalation if the planned reading remains uncertain. This would test whether that one presentation supports clearer form/role observations; it cannot repair old frozen gates or justify direct transfer to manuscript pixels. No new render is authorized by this report alone.

## Reconciled metadata

|PDF page|Drawn object IDs|Embedded grid, each draw|Effective sampling along image axes|
|---|---|---|---|
|16|295/0,297/0|5233×8880,8bits/component|800.0;800.0000200200205ppi|
|31|370/0,372/0|5266×8944,8bits/component|800.0;800.0000099383822ppi|

Page16 MediaBox is470.97×799.2points; page31 is473.94×804.96points. Both Rotate0/UserUnit1. On16 each image matrix has axis lengths470.97/799.19998points; on31,473.94/804.95999points. The small floating deviations from800reflect recorded placement numbers, not a measured physical difference in scanning.

All four occurrences classify as `METADATA_SUGGESTS_DOWNSAMPLING` relative216dpi under the fixed1e-6absolute tolerance. The two readers agree on page frames, ordered occurrence/object identities, dimensions, bit depth and axis sampling. Their raw matrices are preserved. No inference about global page quality, independent acquisition, image-layer purpose or uniqueness of physical copies is made. Fewer output raster samples must not be reported as a percentage of lost information or decipherment.

The producer uses pypdf6.10.0 content/XObject traversal with q/Q/cm/Do and nested Form matrices. The reference uses pdfminer.six20251230 with a non-raster/non-text image-attribute device and its interpreter's CTM. It imports no producer model. Per-axis sampling is72×pixel count divided by the image-axis length in points. Matrix signs/orientation and parser page conventions are not mistaken for pixel alignment. Repeated occurrences are retained; unused resources are not counted as drawn images.

## Scientific checks and source-free versions

Final source-free qualificationv3 passed28checks, four actual producer/reference subprocess stages (valid, nested, singular-transform partial, tampered-output rejection) and three real success/failure/timeout controls. Synthetic105page PDFs had fixed100ppi/300ppi truth; nested noncommuting transforms, rotation, unused/repeated resources and restoration after Form traversal were checked. Deliberate Image get_data calls were refused in both readers. Both actual readers subsequently reported zero Image-decode attempts; no source pixel array was returned or written. Decoded graphics streams were bounded after decompression, not by a hard OS RAM limit.

The first qualificationv1 failed before fixtures/process controls because the base caller lacked pypdf. Original code, failure log and metadata were preserved. Qualificationv2 passed in the existing bundled runtime. Before source, the registered JSON pre-write cap and compact oversized-output receipt handling were implemented and tested in newv3 outputs; v2 success/code snapshots remain intact. Scientific readers, predictions and comparison tolerance did not change. No actual P0 historical partial was added by the source-free invocation failure.

Actual source stages used two ended reader children under30second limits. Required actual guards were clean. The final independent audit checked184bindings; 240selected package/runtime files were fingerprinted, not an entire machine/dependency inventory. Raw commands/PIDs/launch/end/return/timeout/stdout/stderr and all metadata outputs are preserved. JSON cap1MiB is checked before write; pipe sizes after return do not constitute a live hard RAM cap.

P0 `PASS_SCOPED_PROVENANCE`; P1 `SOURCE_IMAGE_METADATA_RECONCILED`; P2 `METADATA_ONLY_NO_SOURCE_VIEW`; P3 `FULL_PHYSICAL_ENCODER_NOT_READY`. Independent metadata implementations are not independent historical witnesses or paleographers. No language/key/meaning/translation or source pen-stroke claim follows.

## Source and exposure preservation

Unchanged E814raw `data/raw/external_methods/E814/01_entity.bin`,67,216,752bytes/105PDFpages; SHA256 `650f47ec6d81942beb35be55ea5a534ff7872601453a11d2d58843b450f4aced`. History lookup was unmatched in the bounded index; completed reports/actual exposure ledger were manually reviewed before registration. That was not first-use, pristine-data or independence proof.

This scope adds two metadata readers, zero visual events, zero image extraction/render/OCR/text extraction/network/native/protected/dictionary body. Graphics streams may be decoded for operators; text-string operands were not used as evidence. The visual ledger remains one acquisition /50successful distinct /52attempted distinct /55events;16/31/98twice,4and19unread,20rendered/unviewed,37–88unrendered. Copies2/collation UNKNOWN; later witness separate.

All artifacts/TEMP/cache stay inside project. Raw checksums, separate witnesses, uncertainty, failed/negative/frozen protocols and results, split/exposure logs, LFS and commit mapping remain preserved. No package install, new environment, GPU/cloud/reset/push/publication/contact. Useful work/state are committed locally. Goal ACTIVE toward29%remaining; latest90%observed.
