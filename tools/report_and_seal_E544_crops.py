from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E544_preregistration.json');bindings={**p['bindings'],**load('data/metadata/E544_output_binding_v1.json')['bindings']};verify_bindings(bindings);assert load('results/E544/v1/independent_raw_strip_coordinate_audit.json')['status']=='pass'
for tag in ['E544_SOURCEFREE_EXACT_PIXEL_CROP_QUALIFICATION','E544_INDEPENDENT_STRIP_COORDINATE_PIXEL_AUDIT']:check_guard(tag)
report='reports/E544_EXACT_DECODED_PIXEL_CROP_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E544 — Exact decoded-pixel crops and lossless exports qualify

Twelve scientific fixtures and the complete64-frame/1600-crop synthetic matrix pass. Every integer crop in the registered smalldomain matches its coordinate-coded pixel oracle; exclusive PNGexports roundtrip the same decodedbytes. Independent audit directly parses generated classicTIFFIFDs/uncompressedstrips and checks all sourcepixels, then independently verifies all cropcoordinates/bytes/hashes. It shares Pillow for PNGdecode and is not a general independentdecoder of arbitrary compressedTIFFs.

The implementation rejects boxes outside stored dimensions rather than clipping; rejects incompatible dimensions/orientation/mode/multiframe headers before loading pixels; enforces a pixelbound; and preserves raw versus library-presentation metadata. Missing orientation remains unspecified. No scaling, rotation, normalization, ink filtering or overwrite occurs. A trace records source/header/box/mode/dimensions and decodedpixelSHA256. Source TIFF/derivedPNGbytes are preserved exactly asbase64/hash in saved JSON; temporaryfiles stayed inside project and their byte snapshots remain after cleanup.

For the already frozen futuref1rannotationbox[1131,1651,1235,1724], the deterministic context is[923,1578,1443,1797]. This is a geometric candidate only, not verified alignment to ink or a physical glyph. Decoded-pixel identity cannot establish that an image is the right folio, annotations use the correct frame, a selected region is one writing unit, or a mark has linguistic meaning. Actualsource acquisition/checksum/selectedfile/header/frame checks remain required. No nativeimages or manualviews/newrequests/LM/GPU/Azure; guards clean.

## Plain-language explanation

**Question.** Can we cut out a manuscript detail without silently changing its pixels or coordinates?

**Approach.** We tested artificialimages whose pixelvalues and every possible small rectangular crop are known, and checked saved outputs with a separate coordinate calculation.

**Findings.** All1600registered crops retain exactly the expected pixels. Invalidframes and out-of-bounds boxes refuse instead of being adjusted.

**Limitations.** These tests verify the cropping tool. They do not yet verify the real manuscript file, annotation location, letterboundaries or meaning.

**Next step.** After fullsourcechecksum, inspect boundedarchiveheaders and acquire only the exact preselectedTRAINfile, then verify its frame before writing-unit analysis.
''',encoding='utf8')
dump(Path('results/E544/retention_validation.json'),dict(status='pass_sourcefree_exact_decoded_pixels',fixtures=12,source_frames=64,integer_crops=1600,native_manual_views=0,actual_native_frame_verified=False))
print(dict(sealed=seal('E544',report,'E544 exactdecodedpixelcrop12fixtures/64sourceframes/1600rectangles independentlypass; losslessPNG/nooverwrite/noadjustment. No nativefile/frame/primitiveverified, source bytes preserved in JSON.', ['src/imaging/exact_tiff_crop.py','tests/test_exact_tiff_crop.py'], 'Source-free decoded-pixel crop/export qualification, not native frame or glyph evidence',bindings)))
