from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
bindings={}
for path in ['data/metadata/E559_preregistration.json','data/metadata/E559_request_binding.json','data/metadata/E559_observation_freeze.json']:bindings.update(load(path)['bindings'])
verify_bindings(bindings)
for tag in ['E559_THREE_PUBLIC_FILE_METADATA_PAGES','E559_QUALIFIED_LITERAL_SIZE_EXTRACTION','E559_INDEPENDENT_LITERAL_METADATA_AUDIT']:check_guard(tag)
a=load('results/E559/independent_metadata_audit.json');assert a['status']=='pass_scoped_size_and_public_view_metadata';o=load('results/E559/public_file_metadata_observations.json');assert o['P1'] and o['P2'];report='reports/E559_OPTICAL_SIZE_AND_PUBLIC_FILE_METADATA_REPORT.md';assert not Path(report).exists();Path(report).write_text('''# E559 — Optical size labels and three explicit public download leads

All 42 observed f1r file candidates have explicit size accessibility labels in their source table's size column: P1 passes. The selected raw TIFF label says 95.7 MB; the first processed TIFF says 143.5 MB. These are rounded interface quantities, not exact payload lengths or verified image-memory requirements. Both original strings and their source tags remain. The collection README label says 57 KB. No numeric reinterpretation or file renaming occurred.

Three fixed public metadata HTML pages, for the README, first processed TIFF and MB450RB_001 raw TIFF, each contain an explicit public download URL with the corresponding observed ID: P2 passes. Only JSON string unescaping was applied; no script ran and no download URL was followed. URLs are leads for a separately scoped source/header check. Image pixels, dimensions, band meanings, calibration and correct page identity remain unverified.

Eight source-free fixtures qualified the literal column reader, including separate date/size fields, row separation, script text, entities, duplicate attributes and malformed closure. Three bounded verified-TLS metadata GETs completed without retry, preview or payload access. Observations were frozen before independent regular-expression source checks verified 47 rows across the saved root and two f1r listings, source tags/labels/IDs, three returned URL strings, receipt counts, caps and hashes. The audit shares entity and JSON decoding, not production column association. Disk guards remain clean. Protected page names are only documentary metadata; no new corpus text or pixel feature was adopted.

Sources remain the author-linked [collection root](https://drive.google.com/drive/folders/1mNQGKQDSCR4M_c2M2JrsU5soghvYwMig), [processed f1r folder](https://drive.google.com/drive/folders/1_J_2ukEJwknW7a2p8NnseypSwTyM28_I) and [raw f1r folder](https://drive.google.com/drive/folders/1h6eXHnTJoo2BIuthnKBlZmtO564Q86kN), plus the three frozen same-ID public file metadata pages. We do not claim exhaustive listings, content verification or a decipherment advance.

## Plain-language explanation

**Question.** How large are the listed images, and is there a public route to their original files and instructions?

**Approach.** We read literal size fields from saved listings and inspected three fixed public metadata pages. We did not open the images or PDF.

**Findings.** Individual raw files are listed at about 96 MB, and the selected processed TIFF at about 144 MB. The small README and both image candidates have explicit public download links.

**Limitations.** These sizes are rounded labels. We still do not know image dimensions, pixel format, precise illumination conditions or whether a processed image covers our ambiguous marks.

**Next step.** Retrieve the small instructions PDF and bounded image-header prefixes, keeping pixels undecoded. Use those findings to choose and budget a minimal source subset before any full image transfer or ink comparison.
''',encoding='utf8');dump(Path('results/E559/retention_validation.json'),dict(status='pass_scoped_literal_metadata',P1=True,P2=True,logical_metadata_requests=3,download_URLs_not_followed=True,no_native_payload=True))
extras=['src/corpus/explicit_listing_columns.py','tests/test_explicit_listing_columns.py']+[s.as_posix() for s in Path('literature/raw/E559').rglob('*') if s.is_file()];print(dict(sealed=seal('E559',report,'E559 literal size metadata available for all42f1r candidates; three exact public metadata pages supply download leads. P1/P2 pass; rounded sizes are not exact bytes, no URL followed or optical payload opened.',extras,'Literal directory size fields and public URL leads, no optical content admission',bindings)))
