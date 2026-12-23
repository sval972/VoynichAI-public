from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E467_preregistration.json');f=load('data/metadata/E467_acquired_source_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E467/v1/summary.json');a=load('results/E467/v1/independent_structured_audit.json');assert a['status']=='pass';check_guard('E467_STRUCTURED_ACQUISITION');check_guard('E467_STRUCTURED_AUDIT');report='reports/E467_STRUCTURED_SOURCE_SCRIPT_READINESS_REPORT.md';urls=[r['tei_url'] for r in p['selected']]
Path(report).write_text('''# E467 — Geographic leads do not supply an admitted Indic comparator

P1source/whitelist arithmetic passes; P2NOT_READY. Three fixed source-order geographic leads retained, two complete XMLsources/one capped partial, total517,351bytes. No admitted1250–1650explicitIndic-script comparator, images or native/protected values.

LJS222case0received266,240bytes before the256KiBcap stopped acquisition; exact partial/error retained and not parsed/adopted. LJS44case1metadata identifies Persian and nasta'liq/naskh, with date text before1756but no normalized date attributes. OversizeLJS63case2identifies Dakhini/nasta'liq and date textA.H.1214–1219(1799–1804), no normalized date attributes. Those geographic labels do not establish the requested script/period. Missing dates remainUNKNOWN under the fixed machine predicate; none is converted or broadened to make a source fit. Catalog labels remain institutional assertions, not independent paleography.

'''+''.join('[Case'+str(i)+' institutional XML]('+u+').\n\n' for i,u in enumerate(urls))+'''
All three selected ordinals/URLs fixed before requests; no replacement source or early-success stopping. Ninefixtures pass. Independent SAX whitelist extraction, source-order selection, exact byte/SHA256/MIME-status retention and separate date/script-name predicates reproduce outcomes. XML grammar/Unicode libraries shared; no independent historical dating or script expertise claimed. Script-name normalization occurs only in an explicitly derived metadata predicate; exact fields and rawXML remain. Incipits/colophons/transcriptions are not output/features; wholeXML is retained source metadata, no manuscript pixels.

Acquisitionbody1.48seconds, guardedproducer/audit3.03/3.03seconds, no physicalstorageevents. The earlier patch-dispatch JavaScriptSyntaxError occurred before filesystem/tool execution and was separately noted; source/scientific values unaffected. No GPU/Azure/contact/publication/reset or corpus/model change. OriginalE466fixed-format failure and all older catalog timeouts remain.

Inference: geographic leads alone are insufficient, and this bounded route is closed without a source-comparison claim. H012remains untested, not rejected. Defer period-handwriting similarity until a genuinely suitable source is available. The current source-grounding/controlled-decoder strategy can continue with known encoded-text controls; modern codepoint/cluster experiments must not be presented as historical paleography or native glyph truth.

## Plain-language explanation

**Question.** Do the first three geographic catalog leads provide a suitable Indian-script comparison?

**Approach.** We fixed the three records, downloaded only their catalog metadata and checked dates and explicit script descriptions.

**Findings.** Two records are available but describe other writing styles and unresolved or late dates. The third metadata file is too large for the fixed cap and remains incomplete. No sample qualifies.

**Limitations.** This is a small source-availability check, not a test against the Indian-script clue. Geography does not identify a script or language.

**Next step.** Keep the clue open for better source material. Continue known-text controls that help us test possible writing-unit and decoding assumptions.

[Protocol](../experiments/E467_STRUCTURED_GEOGRAPHIC_CATALOG_METADATA_PROTOCOL.md), [summary](../results/E467/v1/summary.json), [audit](../results/E467/v1/independent_structured_audit.json).
''',encoding='utf8');dump(Path('results/E467/retention_validation.json'),dict(status='pass_preservation_no_admitted_comparator',selected=3,available=2,incomplete=1,metadata_ready_cases=[],comparator_ready=False,manual_views=0));print(dict(sealed=seal('E467',report,'E467three structured geographic leads retained:2complete/1capped,0admittedIndicperiodcomparators.9fixtures/independentSAX/bytes/criteria audit pass. Geography≠script;H012untested, no images.', ['tools/E467_structured_metadata.py','tests/test_E467_structured_metadata.py','tools/E464_capped_metadata.py','tests/test_E464_capped_metadata.py','logs/E467_patch_dispatch_failure_v1.json']+[q.as_posix() for q in Path('data/raw/E467_reference_metadata').iterdir() if q.is_file()],'Bounded metadata-only geographic leads with source failures and script/date gaps',bindings)))
