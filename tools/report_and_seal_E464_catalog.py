from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E464_preregistration.json');f=load('data/metadata/E464_acquired_catalog_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E464/v1/summary.json');a=load('results/E464/v1/independent_catalog_audit.json');assert a['status']=='pass_preservation_and_scope';check_guard('E464_CATALOG_ACQUISITION');check_guard('E464_CATALOG_AUDIT');assert a['catalog_available'];report='reports/E464_PUBLIC_INDIC_CATALOG_SOURCE_REPORT.md';Path(report).write_text('''# E464 — One exact public catalog index is now available

The registered ordinary HTTP route succeeds:1GET/0redirects/1,532,668bytes ofUTF8HTML, preserved under a checksum. Four transfer/resource fixtures pass. Independent byte length/SHA256/MIME/status and static-anchor parser agree on8,376Data item links. These are link instances, not8,376independent manuscripts or selected eligible samples. The earlier LR051web-tool timeouts remain unchanged.

Availability establishes an inspectable institutional metadata route only. No item date/script selection, manuscript image, transcription, native/protected value, code execution or similarity score. The current catalog snapshot is frozen by acquired bytes, not claimed an immutable institution release or historical dating authority. No script/language/physical unit established. [Institutional source](https://openn.library.upenn.edu/html/indic_contents.html).

Producer body0.764seconds, guardedproducer/audit2.97/3.04seconds, physicaleventsnone. Allfull rawHTML/headers/source receipt and outputbinding retained before audit. NewordinaryHTTP metadata acquisition was separately registered after the bounded search ended; it does not retrospectively make LR051ready. No alternateURL/version/request sweep, image downloads/views, GPU/Azure/contact/publication/reset.

Next freeze a catalog-item metadata selection rule independent of visual resemblance. Preserve every exclusion and uncertainty, choose source-order candidates with explicit1250–1650date/script/access evidence under a separate protocol before any exact image acquisition. Language cannot substitute for script; a dated handwritten comparator still requires physical and genre/hand controls.

## Plain-language explanation

**Question.** Can we retrieve the public catalog that the web reader could not open?

**Approach.** We downloaded one fixed catalog page with strict size/time limits and checked its exact bytes and links.

**Findings.** The catalog is available and can be inspected reproducibly.

**Limitations.** This gives us metadata, not a suitable comparison manuscript yet. We still need to verify the date, script and image access of a particular item.

**Next step.** Apply fixed source-selection rules before choosing or viewing a manuscript.

[Protocol](../experiments/E464_STATIC_INDIC_CATALOG_ACQUISITION_PROTOCOL.md), [receipt](../results/E464/v1/receipt.json), [audit](../results/E464/v1/independent_catalog_audit.json).
''',encoding='utf8');dump(Path('results/E464/retention_validation.json'),dict(status='pass_catalog_availability',catalog_available=True,item_link_instances=8376,manuscript_selected=False,manual_views=0));print(dict(sealed=seal('E464',report,'E464exact public Indic catalog available1GET/1532668bytes/8376link instances, fourfixtures andindependent byte/static-link audit pass. No item selection/pixels/script claim. Next fixed catalog metadata rule.',['tools/E464_capped_metadata.py','tests/test_E464_capped_metadata.py','data/raw/E464_reference_catalog/indic_contents.html'],'Exact metadata-only institutional source acquisition',bindings)))
