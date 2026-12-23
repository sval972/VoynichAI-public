# E544 — Exact decoded-pixel crops and lossless exports qualify

Twelve scientific fixtures and the complete64-frame/1600-crop synthetic matrix pass. Every integer crop in the registered smalldomain matches its coordinate-coded pixel oracle; exclusive PNGexports roundtrip the same decodedbytes. Independent audit directly parses generated classicTIFFIFDs/uncompressedstrips and checks all sourcepixels, then independently verifies all cropcoordinates/bytes/hashes. It shares Pillow for PNGdecode and is not a general independentdecoder of arbitrary compressedTIFFs.

The implementation rejects boxes outside stored dimensions rather than clipping; rejects incompatible dimensions/orientation/mode/multiframe headers before loading pixels; enforces a pixelbound; and preserves raw versus library-presentation metadata. Missing orientation remains unspecified. No scaling, rotation, normalization, ink filtering or overwrite occurs. A trace records source/header/box/mode/dimensions and decodedpixelSHA256. Source TIFF/derivedPNGbytes are preserved exactly asbase64/hash in saved JSON; temporaryfiles stayed inside project and their byte snapshots remain after cleanup.

For the already frozen futuref1rannotationbox[1131,1651,1235,1724], the deterministic context is[923,1578,1443,1797]. This is a geometric candidate only, not verified alignment to ink or a physical glyph. Decoded-pixel identity cannot establish that an image is the right folio, annotations use the correct frame, a selected region is one writing unit, or a mark has linguistic meaning. Actualsource acquisition/checksum/selectedfile/header/frame checks remain required. No nativeimages or manualviews/newrequests/LM/GPU/Azure; guards clean.

## Plain-language explanation

**Question.** Can we cut out a manuscript detail without silently changing its pixels or coordinates?

**Approach.** We tested artificialimages whose pixelvalues and every possible small rectangular crop are known, and checked saved outputs with a separate coordinate calculation.

**Findings.** All1600registered crops retain exactly the expected pixels. Invalidframes and out-of-bounds boxes refuse instead of being adjusted.

**Limitations.** These tests verify the cropping tool. They do not yet verify the real manuscript file, annotation location, letterboundaries or meaning.

**Next step.** After fullsourcechecksum, inspect boundedarchiveheaders and acquire only the exact preselectedTRAINfile, then verify its frame before writing-unit analysis.
