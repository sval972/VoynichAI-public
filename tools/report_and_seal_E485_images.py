from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E485_preregistration.json');f=load('data/metadata/E485_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
s=load('results/E485/v1/summary.json');a=load('results/E485/v1/independent_image_audit.json');b=load('results/E485/v1/independent_restriction_evidence.json');assert a['status']==b['status']=='pass' and s['ready_images']==0
check_guard('E485_IMAGE_ACQUISITION');check_guard('E485_IMAGE_AUDIT');check_guard('E485_RESTRICTION_AUDIT')
report='reports/E485_FULL_HISTORICAL_LEAF_SOURCE_REFUSAL_REPORT.md'
Path(report).write_text('''# E485 — Full-resolution acquisition refused by declared server dimensions

P1source/fixture checks pass; P2NOT_READY for both full-resolution images. Two infoJSONresponses returned200, total2401bytes, with frozen source dimensions matching manifests. Each explicitly declares maximum response width and height4000, below both full-source dimensions. Under the frozen protocol both image GETs were skipped. Zero JPEGdownloads or views, not a network/diskfailure. [Śāradā info](https://iiif.bodleian.ox.ac.uk/iiif/image/12d7922f-ef8d-4f3b-86f9-2faf0bd2cb87/info.json), [Jainanāgarī info](https://iiif.bodleian.ox.ac.uk/iiif/image/f0c1a23b-1eb2-4b2f-a8b8-903f833c8dcb/info.json).

Ten fixtures pass. Source outputs frozen before independent rawchecksum/JSONaudit. Because its no-image branch originally checked only absence and rawbytes, a separately retained outcome-informed supplement explicitly checks both4000limits and mismatching full dimensions. Original preregistered producer/auditor unchanged. Pixeldecoder conformance is not exercised on these failed sources and is not claimed. Guards2.99/3.09seconds; restriction-audit guard recorded separately, no physical disk events.

The source admits a supported reduced response; the historical clue is not refuted. Next separately register a4000-wide derivative of the same two fixed leaves, using ImageAPI2width sizing as documented in the [official specification](https://iiif.io/api/image/2.1/). Such images must be labelled server-resampled derivatives, never full-resolution originals. Dates, damaged-leaf and primary-role uncertainties persist. No replacement leaf, protected text, modelchange or Azure requirement.

## Plain-language explanation

**Question.** Can we download the selected pages at full resolution?

**Approach.** We first checked the library's stated image limits.

**Findings.** The library caps responses at4000pixels per side, so both full-size requests were stopped before downloading pages.

**Limitations.** This says nothing about the handwriting resemblance or language. No page has been inspected.

**Next step.** Obtain the supported smaller versions of these same pages, clearly recording the loss of resolution.
''',encoding='utf8')
dump(Path('results/E485/retention_validation.json'),dict(status='preserved_full_resolution_NOT_READY',info_sources=2,images=0,manual_views=0,declared_response_limit=[4000,4000],H012_tested=False))
print(dict(sealed=seal('E485',report,'E485 full-source requests refused by4000×4000declared response limits; two info records2401bytes, zero images. Ten fixtures/rawchecks and separate restriction evidence pass; H012untested.', ['tools/E485_image_info.py','tests/test_E485_image_info.py','tools/E464_capped_metadata.py','tests/test_E464_capped_metadata.py']+[q.as_posix() for q in Path('data/raw/E485_Indic_leaves').iterdir()],'Full source refusal retained with separately strengthened restriction audit',bindings)))
