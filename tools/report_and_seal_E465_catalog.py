from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E465_preregistration.json');f=load('data/metadata/E465_acquired_catalog_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E465/v1/independent_catalog_audit.json');assert a['status']=='pass_preservation_and_scope' and a['catalog_available'];check_guard('E465_SCHOENBERG_ACQUISITION');check_guard('E465_CATALOG_AUDIT');report='reports/E465_DATED_CATALOG_METADATA_SOURCE_REPORT.md';Path(report).write_text('''# E465 — Exact dated sibling institutional catalog available

One fixed publicHTTPSGET succeeds, zero redirects,188,675UTF8HTMLbytes and943Data link instances. Four existing capped-transfer fixtures and independent byte/MIME/status/static-link audit pass. This is a separate Schoenberg collection index, never treated as membership in the E464Indic list. Link counts are not manuscript counts or eligible comparison samples.

The source is institutional catalog metadata. Current rawbytes/headers/checksum and sourcebinding preserved before audit. No individual period/script eligibility decision, image, transcription or new native/protected feature. Source availability and exact retention do not establish historical date/script truth or a native relationship. [Primary catalog](https://openn.library.upenn.edu/html/0001.html).

Derived entrypoints are bound exact copies of the E464acquisition/auditor with experiment/filename/marker/tag substitutions, preserving shared capped-transfer helpers/tests. Independent byte/static-parser verification does not claim independently repeated network acquisition. Producer body0.707seconds/guards3.02and3.03seconds, clean physical events. No external scripts executed, GPU/Azure/contact/publication/reset. EarlierLR052webtimeout unchanged.

Next freeze source-order extraction of place/date/link metadata, preserving exclusions/uncertainty and keeping the same1250–1650andexplicitscript criteria. Specificitem documentation must resolve script/access before image acquisition; do not choose a source from pleasing glyph resemblance or treat language alone as script.

## Plain-language explanation

**Question.** Can a related catalog provide the date information missing from the first index?

**Approach.** We retrieved one observed institutional catalog URL under fixed caps and independently checked the saved bytes and links.

**Findings.** The catalog is available as a stable local snapshot for further metadata inspection.

**Limitations.** No manuscript has yet been selected as a suitable script comparison, and no images have been viewed.

**Next step.** Apply fixed date/place selection rules, then check the script and image route of the first eligible source.

[Protocol](../experiments/E465_SCHOENBERG_METADATA_INDEX_PROTOCOL.md), [receipt](../results/E465/v1/receipt.json), [audit](../results/E465/v1/independent_catalog_audit.json).
''',encoding='utf8');dump(Path('results/E465/retention_validation.json'),dict(status='pass_catalog_availability',catalog_available=True,bytes=188675,link_instances=943,manuscript_selected=False,manual_views=0));print(dict(sealed=seal('E465',report,'E465dated sibling catalog available1GET/188675bytes/943link instances,4fixtures/independent raw/static-link audit pass. No image/item selection or script claim.', ['tools/E464_capped_metadata.py','tests/test_E464_capped_metadata.py','data/raw/E465_reference_catalog/0001.html'],'Exact sibling catalog metadata with source boundaries preserved',bindings)))
