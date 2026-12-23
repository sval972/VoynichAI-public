from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E484_preregistration.json');f=load('data/metadata/E484_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
s=load('results/E484/v1/summary.json');a=load('results/E484/v1/independent_manifest_audit.json');assert a['status']=='pass' and a['ready_checked']==2
check_guard('E484_MANIFEST_ACQUISITION');check_guard('E484_MANIFEST_AUDIT')
report='reports/E484_FIXED_INDIC_MANIFEST_SOURCE_REPORT.md'
Path(report).write_text('''# E484 — Both fixed historical leaf resources resolve in preserved manifests

P1independent source/selection audit passes. P2both fixed leaf resources resolve: Śāradā fol.2r, canvas ordinal10of134,8213×7400; Jainanāgarī1r, ordinal0of232,11096×6756. Exact labels are unique in their source sequence. Both records contain a single JPEG-designated resource with an advertised IIIFImage2service. The resource IDs are service-base URLs; this establishes metadata routes, not successful JPEG downloads or primary text/letter truth. [First manifest](https://iiif.bodleian.ox.ac.uk/iiif/manifest/2b276db3-7815-4ec3-b3a4-e3cdf7058621.json), [second manifest](https://iiif.bodleian.ox.ac.uk/iiif/manifest/f6e2a7fa-dba5-44fc-accb-3d376ea29106.json).

Two GETs returned200with no redirects, total338,307bytes. Both rawJSONbodies,headers,hashes and source-order selections are retained. Ten fixtures pass, including strict ambiguity/dimension refusals. Outputs were frozen before independent direct JSONtraversal checked dimensions, exact labels, annotation URLs and rights attribution. JSONparser shared; this is not independent historical dating or paleography. The advertised attribution retains CC BY-NC4.0photo terms; a separate manifest license field is absent rather than invented.

Acquisitionbody2.59seconds, guard5.34seconds; auditguard3.04seconds, no physical disk events. Zero image downloads/manualviews/native or protected text/modelchanges. Śāradā dating remains tentative and its first leaf damaged; Jainanāgarī1r's primary-text role unverified. H012is still untested. Next acquire only these two fixed leaves under a separately frozen size/request protocol.

## Plain-language explanation

**Question.** Do the library's indexes identify the exact historical pages we selected?

**Approach.** We downloaded both indexes and checked page names, dimensions and image routes independently.

**Findings.** Both exact pages have unambiguous image entries.

**Limitations.** We have not downloaded or inspected the handwriting. These are two later historical examples, not proof of a Voynich origin or language.

**Next step.** Download the fixed pages and assess observable writing features without assigning sounds or meanings.
''',encoding='utf8')
dump(Path('results/E484/retention_validation.json'),dict(status='pass_source_routes',ready_cases=2,raw_bytes=338307,source_images=0,manual_views=0,H012_tested=False))
print(dict(sealed=seal('E484',report,'E484 two exact manifests available338,307bytes; fixed leaf resources resolve with image services. Ten fixtures and independent metadata audit pass, no images/H012test.', ['tools/E484_manifest_leaf.py','tests/test_E484_manifest_leaf.py','tools/E464_capped_metadata.py','tests/test_E464_capped_metadata.py']+[q.as_posix() for q in Path('data/raw/E484_Indic_manifests').iterdir()],'Fixed leaf metadata availability, no image or script-origin inference',bindings)))
