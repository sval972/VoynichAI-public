from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
p=load('data/metadata/LR055_preregistration.json');verify_bindings(p['bindings'])
raw=['literature/raw/LR055_search_args_results.json','literature/raw/LR055_open1_args_results.json']
search,opened=[load(v) for v in raw]
assert [v['q'] for v in search['args']['search_query']]==p['queries']
assert 'Empty search results' in search['result'] and 'Loading' in opened['result']
o=Path('results/LR055');o.mkdir(parents=True,exist_ok=False)
dump(o/'retention_validation.json',dict(status='NOT_READY',queries=2,substantive_opens=1,
 finds=0,admitted_items=0,observed_catalog_route='https://digital.bodleian.ox.ac.uk/search/',
 provider_static_page_has_loading_placeholder=True,individual_metadata_unresolved=True,
 image_requests=0,source_pixel_views=0,H012_refuted=False))
report='reports/LR055_NAMED_ASTROLOGY_CATALOG_ROUTE_REPORT.md'
Path(report).write_text('''# LR055 — Named astrology lead remains unresolved in the static search route

The two fixed Oxford title queries returned no item leads. Following the previously observed institutional Advanced Search link reached its search page, but the provider representation contained a loading placeholder and footer rather than an individual catalog result. No script, shelfmark or individual image route was resolved; the 1644 dated narrative lead remains a lead.

This is NOT_READY in the bounded static route. It does not establish that the manuscript is absent or inaccessible through the institution's interactive search. No guessed identifier, date change, image view, transcription or script-origin claim occurred. [Observed search route](https://digital.bodleian.ox.ac.uk/search/).

Next a separately registered text-only browser interaction may inspect the actual catalog search interface and preserve its result metadata. Keep the same period/script/image-route requirements and record any incidental interface exposure. Do not infer the script from Sanskrit language or enter source words into a native decoder.

## Plain-language explanation

**Question.** Can we locate the exact record for the named historical astrology manuscript?

**Approach.** We searched its documented title and followed Oxford's real search link.

**Findings.** The static page does not show the catalog results, so the exact record remains unresolved.

**Limitations.** A loading page is an access limitation, not evidence against the manuscript or the Indian-script clue.

**Next step.** Inspect the institutional search interface as metadata only, under a separate bounded protocol.

Two queries, one substantive open, zero finds/images/views. Exact arguments/provider representations preserved; no original HTTP/image bytes claimed. No native/protected data, GPU, cloud, contact, publication or reset.
''',encoding='utf8')
print(dict(sealed=seal('LR055',report,
 'LR055 named Oxford astrology lookup NOT_READY: two queries and one static catalog open, loading placeholder, individual script/record unresolved. No images or native values; H012 untested.',
 raw+['tools/complete_LR055_source_note.py'],
 'Bounded named-item metadata search with static interface limitation',
 {**p['bindings'],**{v:sha(v) for v in raw}})))
