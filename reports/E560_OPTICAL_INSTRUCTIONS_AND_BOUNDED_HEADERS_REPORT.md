# E560 — One raw TIFF header verified; processed route returns HTML

P1 fails: the fixed processed-image request returns a 2,488-byte HTML response rather than TIFF data. No warning form was followed. The fixed raw MB450RB_001 request returns HTTP206 bytes0–65535 of a declared100,298,989-byte resource. Its first classic-TIFF directory is complete inside that prefix: width8,176, height6,132, bits-per-sample16, one sample, uncompressed, black-is-zero, orientation1, one strip starting at28,525 with100,270,464bytes, and next-IFD offset0. No pixels or other IFD were decoded. Sample-format is not explicit in selected fields; no default was inserted. Source/page alignment and exact band meaning remain unverified.

The complete collection README is58,338bytes, SHA256 `02183484db3d238325d87b46f8c48676efeac53bce7a03b4af40f141fa2af157`, one extracted page. It supplies imaging credit and processing cautions, so P2 passes. The instructions describe 2014 capture at the Beinecke, raw16-bit TIFFs, capture-condition properties metadata, and attributed exposure calibration/reference-reflector and median-filter steps before pseudo-color rendering. These are documentation claims, not independently verified physical calibration. Requested credit is “The Lazarus Project and The Chester F. Carlson Center for Imaging Science at Rochester Institute of Technology”; the manuscript is Beinecke MS408 and the particular folio. The captured [public README metadata page](https://drive.google.com/file/d/1nzKNlV2BqCEz3VvheAFZ_4IULFwLExng/view) binds its public download link. This report paraphrases the source within180words and quotes fewer than25words.

Exactly three bounded source requests completed; only the small PDF and prefixes are retained, with hashes, headers and refusals. Twelve source-free TIFF fixtures pass. Initial inspection stopped before fixtures because system Python lacked pypdf; the failure and clean guard remain. Recovery copied the existing bundled pure-Python pypdf6.10.0 into a new project-local environment, verified every copied file hash, and reran unchanged inspection without new requests. A separately frozen audit version changes only the guard name to the successful recovery run. An independent integer-byte reader agrees on11selected scalar/vector fields; PDF text matches a same-library repeat, not an independent-software claim. PDF figures remain unrendered. No language, native unit, sound, meaning or translation was inferred. All physical disk guards are clean.

## Plain-language explanation

**Question.** What are these optical files, and what precautions do their instructions require?

**Approach.** We fetched a small instructions PDF and only the beginning of two fixed image resources. We checked technical headers without opening pictures.

**Findings.** One raw file has a readable high-resolution16-bit image header. The processed route returned a warning webpage, so it did not pass. The instructions explain that displayed colors can involve calibration and filtering.

**Limitations.** We still have not seen the optical pixels or aligned them to our ordinary scan. A different color or apparent gap would not automatically prove different ink or a separate character.

**Next step.** Inspect the saved raw file's bounded technical metadata for capture conditions, then choose a small, justified set of raw bands. Verify complete files and common geometry before testing the already ambiguous training-page marks.
