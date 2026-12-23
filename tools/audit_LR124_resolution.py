from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlsplit,parse_qs
import json,hashlib
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
def stamp(s):return datetime.strptime(s,'%Y-%m-%d %H:%M:%S UTC').replace(tzinfo=timezone.utc) if s.endswith(' UTC') else datetime.fromisoformat(s)
reg=load('data/metadata/LR124_preregistration.json');r=load('results/LR124/v1/target_freeze.json')
for p,h in dict(reg['bindings'],**r['source_bindings']).items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
meta=load('literature/notes/LR124/01_current_Google_metadata.json');choice=load('literature/notes/LR124/02_literal_PDF_choice.json');result=load(r['source'])
assert meta['args']==dict(open=[dict(ref_id=reg['exact_source_URL'])],response_length='long') and stamp(reg['utc'])<stamp(meta['utc'])
assert choice['before_request'] and choice['source_line']==24 and choice['link_id']==8 and choice['args']==result['args']==dict(click=[dict(ref_id='turn47view0',id=8)],response_length='long')
assert stamp(meta['utc'])<=stamp(choice['utc'])<=stamp(result['utc']) and 'L24:' in meta['result'] and '8†Download PDF' in meta['result']
for a in r['anchors']:assert load(a['source'])['result'][a['start']:a['end']]==a['literal']
assert result['result'][r['start']:r['end']]==r['literal_target_url'] and 'Cache miss' in result['result']
u=urlsplit(r['literal_target_url']);q=parse_qs(u.query);assert u.scheme=='https' and u.hostname=='books.google.com' and u.path.endswith('.pdf') and q['id']==['rEEJAAAAQAAJ'] and q['output']==['pdf']
assert not r['url_constructed_or_modified'] and len(list((root/'literature/notes/LR124').glob('*.json')))==3
assert (r['managed_opens_clicks'],r['finds'],r['ordinary_GETs'],r['images'])==(2,0,0,0) and not r['managed_PDF_contents_received']
for tag in ['LR124_registration_v1','LR124_target_freeze_v1']:
    g=load('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
q=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_PROVENANCE_SELECTION_AND_CAPS',P1=r['P1'],P2=r['P2'],P3=r['P3'],
 managed_opens_clicks=2,managed_PDF_resolution_attempts=1,ordinary_GETs=0,finds=0,image_views=0,raw_PDF_or_rule_admitted=False,
 anchors_checked=len(r['anchors']),bindings_checked=len(reg['bindings'])+len(r['source_bindings']),producer_imports=False,
 source_URL_exact=True,signature_validity='UNKNOWN',external_peer_review=False,no_native_or_protected_body=True,scope_closed=True)
with (root/'results/LR124/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(q,f,indent=2);f.write('\n')
print(json.dumps(q))
