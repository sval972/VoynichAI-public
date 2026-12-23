from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
p=load('data/metadata/LR054_preregistration.json');verify_bindings(p['bindings'])
raw=['literature/raw/LR054_search_args_results.json','literature/raw/LR054_open1_args_results.json',
     'literature/raw/LR054_open2_args_results.json']
packets=[load(v) for v in raw]
assert [v['q'] for v in packets[0]['args']['search_query']]==p['queries']
assert 'Empty search results' in packets[0]['result']
assert len(packets[1]['args']['open'])==3 and len(packets[2]['args']['click'])==1
assert '403' in packets[1]['result'] and '1644' in packets[2]['result']
o=Path('results/LR054');o.mkdir(parents=True,exist_ok=False)
dump(o/'consulted_metadata_ledger.json',[
 dict(source='https://cudl.lib.cam.ac.uk/',status='WEB_403_UNAVAILABLE',admitted=False,no_bypass=True),
 dict(source='https://www.lib.ed.ac.uk/',status='WEB_INTERNAL_ERROR_UNAVAILABLE',admitted=False,cause_unknown=True),
 dict(source='https://digital.bodleian.ox.ac.uk/',status='COLLECTION_LINK_AVAILABLE',admitted=False,
      followed_source='https://digital.bodleian.ox.ac.uk/collections/south-asian/'),
 dict(source='https://digital.bodleian.ox.ac.uk/collections/south-asian/',status='DATED_NARRATIVE_LEAD_SCRIPT_UNRESOLVED',
      named_work='Jyotiratnamala (Garland of Jewels on Astrology)',catalog_stated_copy_year=1644,
      estimated_or_era_conversion_adopted=False,explicit_script=None,individual_shelfmark=None,
      individual_digital_image_route=None,admitted=False)])
dump(o/'retention_validation.json',dict(status='NOT_READY',queries=4,substantive_opens=4,
 provider_open_failures=2,finds=0,admitted_items=0,image_requests=0,manual_source_views=0,
 full_args_provider_representations_preserved=True,raw_HTTP_or_image_bytes_not_claimed=True,
 H012_refuted=False,period_bounds_unchanged=[1250,1650]))
report='reports/LR054_UNIVERSITY_PERIOD_SCRIPT_SOURCE_REPORT.md'
Path(report).write_text('''# LR054 — University metadata route remains unready for an Indic image comparison

Four fixed queries returned no item leads. Four substantive metadata opens were retained: Cambridge's root returned403, Edinburgh's returned a provider internal error, and Digital Bodleian's root and linked South Asian collection page were readable. The unavailable routes were not bypassed. Zero source image requests/views, finds or admitted comparators.

The Bodleian collection narrative names Śrīpati's Jyotiṣaratnamālā (Garland of Jewels on Astrology), copied in1644. That is a dated period lead, but this inspected narrative does not resolve its script, individual shelfmark or individual image route. A Sanskrit language label and broader digital collection cannot substitute for those fields. No item is admitted or selected for resemblance. [Institutional collection](https://digital.bodleian.ox.ac.uk/collections/south-asian/).

The earlier1250–1650date window and explicit-script/digitization requirements remain unchanged. This is NOT_READY under a bounded route, not evidence against H012, Hindi, Indic handwriting or the existence of appropriate sources. Web representations are preserved with exact arguments; they are not original HTTP or image bytes. No date conversion, source transcription, glossary, model or protected native input was used.

Next a distinct documented item-catalog/metadata route may resolve the Bodleian narrative lead; do not guess a manuscript identifier or broaden the period window. Native image comparison remains deferred until a source meets all gates. The research can meanwhile continue with a separately qualified interpretation family and independently supported picture/text anchors.

## Plain-language explanation

**Question.** Can a different university catalog provide a fair historical Indian handwriting sample?

**Approach.** We kept the same date and script requirements and searched three institutional routes with a fixed budget.

**Findings.** Some sites were unavailable. Oxford provides a useful dated Sanskrit astrology lead, but its exact script and image record remain unresolved.

**Limitations.** This is an access and metadata limit. It does not reject the Indian-script clue or tell us what Voynich's language is.

**Next step.** Resolve a documented individual catalog record before inspecting handwriting or comparing shapes.

All arguments/results retained inliterature/raw/LR054*.json; primary paraphrases<=120words/source,quotes0. No images/GPU/Azure/contact/publication/reset or physical storage events involved.
''',encoding='utf8')
bindings={**p['bindings'],**{v:sha(v) for v in raw}}
print(dict(sealed=seal('LR054',report,
 'LR054 university metadata route NOT_READY:fourqueries/fouropens(two unavailable),dated1644Sanskrit narrative lead butscript/itemimageunresolved. No images, criteria unchanged,H012untested.',
 raw+['tools/complete_LR054_source_note.py'],
 'Bounded primary university metadata readiness, no handwritten pixel or script-family inference',bindings)))
