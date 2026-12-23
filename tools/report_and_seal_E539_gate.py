from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E539_preregistration_v2.json');bindings={**p['bindings'],**load('data/metadata/E539_output_binding_v2.json')['bindings'],**load('data/metadata/E539_audit_v3_binding.json')['bindings']};verify_bindings(bindings);a=load('results/E539/v2/independent_scalar_ifd_audit_v3.json');assert a['status']=='pass'
for tag in ['E539_RAW_IFD_METADATA_QUALIFICATION_V2','E539_INDEPENDENT_SCALAR_IFD_AUDIT_V3']:check_guard(tag)
for tag in ['E539_SOURCEFREE_TIFF_METADATA_QUALIFICATION','E539_INDEPENDENT_SCALAR_IFD_AUDIT_V2']:
    g=load(f'logs/storage_resume_2026_10_03/{tag}_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
report='reports/E539_SOURCEFREE_RASTER_METADATA_GATE_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E539 — Synthetic image metadata gates qualify; presentation dimensions were a trap

The separately versioned v2gate passes20scientific fixtures and all1296generated TIFF cases. A direct scalarIFD parser, importing neither Pillow nor the production gate, verifies every saved raw-byte header and status:192metadata-match candidates,96unqualifiedmode refusals and1008orientation-transform refusals. Nine explicit archive-route cases also agree. No actual manuscript archive header, native pixel or protected content was accessed.

## What the failures taught us

Original v1stops at an orientation fixture before any matrix: Pillow11.3reports swapped width/height for orientation5–8, so a comparison against those presentation dimensions gives dimension mismatch instead of the intended orientation refusal. The frozen v1code/test/log/preregistration remain. v2reads stored TIFFtags256/257 and records Pillow's reported dimensions separately. A newfixture checks raw4×3versusreported3×4 for orientation6. Installed plugin source is copied and hashed; its lines1463–1467 explicitly implement that reported-size change. Its loading path can also apply orientation; nontrivial tags therefore remain refused before any future pixel use.

The first independent v2audit then stops on absent BitsPerSample(tag258) in a generated one-bit TIFF. The producer correctly recorded absence and refused its unsupported mode. A separately frozen v3auditor handles absence explicitly as an empty list, without inventing a default or changing any producer result. Both failed versions and clean physical guards are retained. A supplemental receipt corrects the registration's inaccurate source_executed_as_module=False wording: the installed Pillow dependency was imported, but the copied source file was not executed as a standalone script. This does not affect the header results.

TIFF width/height/bits/orientation fields are documented in the [Library of Congress tag reference](https://www.loc.gov/preservation/digital/formats/content/tiff_tags.shtml). Adobe describes orientation1as rows beginning at the top and columns at the left in its [TIFFnamespace documentation](https://developer.adobe.com/xmp/docs/xmp-namespaces/tiff/). An absent orientation tag remains unspecified in our record; it is not silently filled or treated as independent proof of physical orientation. One search/two official opens preceded registration, with no native images.

## Gate scope and limits

Only explicitly declared full IIP-relative packaging routes match; a basename alone cannot. Missing/multiple routes refuse, as do unsafe/duplicate/unsupported headers and oversized members. These packaging routes are hypotheses, not verified archive layout. No arbitrary tree extraction is implemented here.

For a raster header, single-frame TIFF, exact stored dimensions, absent/orientation1, qualifiedL/RGBmode and8-bit samples are necessary for a metadata candidate. Other conditions refuse without rotating, scaling, clipping, spelling correction or folio inference. The test includes a manually constructed classic TIFF independent of Pillow's writer and patches load() to forbid pixel decoding. The large synthetic matrix's counts are fixed arithmetic controls, not manuscript frequencies. The independent parser covers its generated classic TIFF shapes, not every valid or malicious TIFF. Shared codecs and potential metadata-parser resource limits remain; future source access must have byte/entry/dimension caps and a role gate.

Even an exact metadata match is explicitly FRAME_UNVERIFIED. It cannot establish that a label identifies the right folio, the annotation uses the actual raster coordinates, the marked region is one physical glyph, or a stroke has a linguistic role. Subsequent fixedTRAINf1r/image210/annotation1421 is unchanged. E532must first finish and verify the full compressed source. Then a separate protocol can inventory bounded headers, select only the exactTRAINfile, verify its metadata and inspect its frame. Protected image bodies and all annotation labels remain excluded. No new source pixel view, model training, GPU/Azure, publication or researcher contact occurred. Successful guards are clean; the two software failures are not disk errors.

## Plain-language explanation

**Question.** Can we trust the image file and coordinates before examining manuscript marks?

**Approach.** We made artificial image files, tested exact filename matching and header checks, and checked the file bytes with a second parser.

**Findings.** The tests caught an image-library behavior that could swap reported dimensions. The corrected gate keeps stored dimensions separate and refuses cases needing a rotation. All declared artificial cases now pass, with earlier failures preserved.

**Limitations.** These are artificial files. No manuscript image or annotation frame has been verified yet, and matching metadata cannot prove what a mark means.

**Next step.** Finish the source download/checksum, then apply a separately registered exactTRAINfile and frame check before any writing-unit analysis.
''',encoding='utf8')
dump(Path('results/E539/retention_validation.json'),dict(status='pass_sourcefree_metadata_only_failures_preserved',fixtures=20,synthetic_cases=1296,route_cases=9,native_archive_headers_or_pixels=0,v1_orientation_failure_preserved=True,audit_v2_missing_tag_failure_preserved=True,actual_frame_verified=False))
extra=['src/imaging/raster_metadata_gate.py','src/imaging/raster_metadata_gate_v2.py','tests/test_raster_metadata_gate.py','tests/test_raster_metadata_gate_v2.py']+[p.as_posix() for p in Path('literature/raw/E539').rglob('*') if p.is_file()]
print(dict(sealed=seal('E539',report,'E539 preserves orientation-metadata v1failure/missing-tag v2auditfailure; corrected gate20fixtures/1296synthetic TIFFs/9routes independently pass. Stored versus reported dimensions separate, no native header/pixels or frame verification.',extra,'Source-free exact-route and TIFF metadata contract qualification, not actual raster identity or glyph evidence',bindings)))
