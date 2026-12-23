from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers_date_v2 import check_guard,seal

reg=load('data/metadata/LR034_scope_registration.json')
assert sha(reg['scope'])==reg['scope_sha256']
for p,h in reg['bindings'].items(): assert sha(p)==h,p
check_guard('LR034_selected_pages_v1')
assert len(reg['selected'])==2
requests=[load('literature/raw/LR034/ordinary_request'+str(i)+'.json') for i in (1,2)]
for i,(r,s) in enumerate(zip(requests,reg['selected']),1):
    assert r['request_index']==i and r['status']==200 and r['verified_TLS'] and r['no_retry'] and r['successful_JPEG_candidate'] and r['entire_returned_body_within_cap']
    assert sha(r['path'])==r['sha256'] and Path(r['path']).stat().st_size==r['bytes'] and r['path']==s['target_path']
    assert r['requested_url']==s['image_url'] and r['canvas_id']==s['canvas_id'] and r['selection_sha256']==sha('data/metadata/LR034_scope_registration.json')
    m=load(s['manifest_path']); assert sha(s['manifest_path'])==s['manifest_sha256']
    canvas=[c for c in m['sequences'][0]['canvases'] if c['@id']==s['canvas_id']]; assert len(canvas)==1
    assert canvas[0]['images'][0]['resource']['@id']==s['image_url'] and canvas[0]['label']==s['canvas_label'] and m['license']==s['license']
    with Image.open(s['target_path']) as im:
        assert im.format=='JPEG' and im.size==(s['expected_width'],s['expected_height']); im.verify()
assert [s['canvas_id'].split('/')[-1] for s in reg['selected']]==['7','5']
O=Path('results/LR034'); assert not O.exists(); O.mkdir()
dump(O/'readiness_predictions.json',dict(status='key_NOT_READY_plaintext_passage_anchor_available',P1=dict(prediction=reg['P1'],grade='PASS',observation='two distinguishable writing blocks',no_complete_reading_claim=True),P2=dict(prediction=reg['P2'],grade='FAIL',observation='attribution statement without explicit key or procedure',no_replacement_page=True),development_pages_only=True,no_native_mapping=True,independent_paleographic_replication=False))
report='reports/LR034_HISTORICAL_KEY_ALIGNMENT_READINESS_REPORT.md'; text=Path(report).read_text(encoding='utf-8')
assert all('**'+p+'.**' in text for p in ('Question','Approach','Findings','Limitations','Next step'))
summary=text.split('## New observations and source claims')[1].split('## Frozen scope')[0]; assert len(summary.split())<=reg['max_new_source_summary_words']
prior=prior_checks()
dump(O/'retention_validation.json',dict(status='pass',prior_unique_E_hash_checks=len(prior),request_bodies_checked=2,canvas_selections_checked=2,JPEG_decodes_checked=2,source_summary_words=len(summary.split()),direct_quotation_words=0,not_independent_handwriting_or_key_replication=True))
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True,failed_P2_preserved=True,no_actual_key_or_Voynich_decipherment=True))
extras=[reg['scope']]+[p.as_posix() for p in Path('literature/raw/LR034').rglob('*') if p.is_file()]
note='LR034 bounded historical key/alignment readiness:P1PASS(two distinguishable blocks)/P2FAIL(commentary attribution notkey/procedure). Original1v ordinaryLatin anchors exposed transcript page, separate signs unverified.2preselectedwholeJPEGs/2requests retained; no key/native mapping or withheld reader accuracy. Exactretention/guardPASS; next registered physical glyph/paired-span inventory if support sufficient.'
print(dict(status='sealed',paths=seal('LR034',report,note,extras,'Bounded historical key/alignment readiness, failed explicit-key prediction preserved')))
