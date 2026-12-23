from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal

reg=load('data/metadata/LR033_scope_registration.json')
assert sha(reg['scope'])==reg['scope_sha256']
for p,h in reg['prior_bindings'].items(): assert sha(p)==h,p
amend=load('data/metadata/LR033_two_document_amendment_v2.json')
selection=load('data/metadata/LR033_page_selection_v1.json')
for record in (amend,selection):
    for p,h in record['bindings'].items(): assert sha(p)==h,p
for tag in ('LR033_manifest_candidates_v2','LR033_selected_pages_v1'): check_guard(tag)
calls=[load('literature/raw/LR033_web_call'+str(i)+'.json') for i in range(1,5)]
budgets=dict(queries=sum(len(c['args'].get('search_query',[])) for c in calls),web_opens_clicks=sum(len(c['args'].get('open',[]))+len(c['args'].get('click',[])) for c in calls),finds=sum(len(c['args'].get('find',[])) for c in calls),ordinary_requests=4,selected_images=2)
assert budgets==dict(queries=2,web_opens_clicks=6,finds=0,ordinary_requests=4,selected_images=2)
requests=[load('literature/raw/LR033/ordinary_request'+str(i)+'.json') for i in range(1,5)]
for i,r in enumerate(requests,1):
    assert r['request_index']==i and r['status']==200 and r['verified_TLS'] and r['no_retry'] and r['entire_returned_body_within_cap']
    assert sha(r['path'])==r['sha256'] and Path(r['path']).stat().st_size==r['bytes']
    assert r['successful_manifest_candidate'] if i<=2 else r['successful_JPEG_candidate']
for i,s in enumerate(selection['selected']):
    m=load(s['manifest_path']); assert m['@type']=='sc:Manifest' and m['license']==s['license']
    eligible=[c for c in m['sequences'][0]['canvases'] if re.fullmatch(r'1r(?:\s*\(\d+\))?',c['label'])]
    assert eligible and eligible[0]['@id']==s['canvas_id'] and eligible[0]['label']==s['canvas_label']
    assert requests[i+2]['requested_url']==s['image_url'] and requests[i+2]['selection_sha256']==sha('data/metadata/LR033_page_selection_v1.json')
    assert requests[i+2]['path']==s['target_path']
    with Image.open(s['target_path']) as image:
        assert image.format=='JPEG' and image.size==(s['expected_width'],s['expected_height']); image.verify()
assert [s['canvas_id'].split('/')[-1] for s in selection['selected']]==['6','7']
O=Path('results/LR033'); assert not O.exists(); O.mkdir()
dump(O/'source_readiness.json',dict(status='source_access_READY_reading_alignment_NOT_READY',budgets=budgets,returned_bytes=sum(r['bytes'] for r in requests),catalogues_distinct=True,no_independent_key_or_alignment=True,no_native_adoption=True,source_summary_word_budget=180,summary_confined_to_report_findings_and_short_plain_language=True,no_more_source_requests_in_this_scope=True))
report='reports/LR033_HISTORICAL_ILLUSTRATED_CIPHER_SOURCE_REPORT.md'
text=Path(report).read_text(encoding='utf-8')
assert all('**'+p+'.**' in text for p in ('Question','Approach','Findings','Limitations','Next step'))
prior=prior_checks(); dump(O/'retention_validation.json',dict(status='pass',prior_unique_E_hash_checks=len(prior),body_hashes_checked=4,manifest_selections_checked=2,JPEG_decodes_checked=2,not_independent_visual_or_historical_replication=True))
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True,reading_alignment_ready=False,no_complete_codebook_or_mapping=True))
extras=[reg['scope'],'literature/notes/LR033_two_document_identity_amendment_v2.md','literature/notes/LR033_visual_review_receipt.md']+[p.as_posix() for p in Path('literature/raw/LR033').rglob('*') if p.is_file()]+['literature/raw/LR033_web_call'+str(i)+'.json' for i in range(1,5)]
note='LR033 historical illustrated-cipher comparator sourceaccessREADY/readingalignmentNOT_READY: distinct BSB originalCod.icon.242(1420–1430) and SchulteCod.icon.242a(1910),2manifests/2preselectedwholepages/4publicrequests retained. Catalogue-based1r selection doesnotalignpassages; no independent key or Voynich mapping. Exactbudgets/guards/retentionPASS; allpriornegative results preserved. Next separatelyregister groundedhistorical key/alignment study.'
print(dict(status='sealed',paths=seal('LR033',report,note,extras,'Bounded primary historical comparator source identity and visual readiness, no native decipherment')))
