"""Separate documentary record auditor, no producer import/request/body reading."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
r=read('data/metadata/LR128_preregistration.json');e=read('results/LR128/v1/evidence_freeze.json');b=dict(r['bindings']);b.update(e['bindings'])
for p,h in b.items():assert sha(p)==h,p
notes=sorted((R/'literature/notes/LR128').glob('*.json'));assert len(notes)==11
q=[read(notes[i].relative_to(R).as_posix()) for i in [0,5]];assert [n['args']['search_query'][0]['q'] for n in q]==r['queries']
assert all(set(n['args'])=={'search_query','response_length'} for n in q)
cs=[]
for i,j in [(1,2),(3,4),(6,7),(8,9)]:
    c=read(notes[i].relative_to(R).as_posix());n=read(notes[j].relative_to(R).as_posix())
    assert c['args']==n['args'] and stamp(c['utc'])<=stamp(n['utc'])<stamp(e['utc']);cs.append(c)
assert [c['query'] for c in cs]==[1,1,2,2] and [c['ref'] for c in cs]==['turn58search0','turn58search1','turn61search0','turn62view0']
assert all(set(c['args'])=={'open','response_length'} for c in cs[:3]) and cs[3]['args']['click']==[dict(ref_id='turn62view0',id=7)]
assert stamp(r['utc'])<stamp(q[0]['utc'])<=stamp(cs[0]['utc'])<=stamp(cs[1]['utc'])<=stamp(q[1]['utc'])<=stamp(cs[2]['utc'])<=stamp(cs[3]['utc'])
for a in e['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
assert len(e['anchors'])==20
s=e['selection'];assert s==read('literature/notes/LR128/11_selection_and_limits.json')
assert s['P1a']==s['P1b']=='PASS_METADATA_IDENTITY_ONLY' and s['P2a'].startswith('NOT_READY') and s['P2b']=='PASS_LITERAL_DOWNLOAD_POINTER_ONLY_EPUB_FETCH_FAILED'
assert 'Download PDF' in read('literature/notes/LR128/08_open3.json')['result'] and 'Cache miss' in read('literature/notes/LR128/10_click4.json')['result']
assert e['searches']==2 and e['opens_clicks']==4 and not e['book_bytes_admitted'] and e['scope_closed'] and e['metadata_not_original_rule_reading']
x=read('data/metadata/LR128_exposure_log.json');assert not x['pristine_evaluation_claimed'] and x['failed_EPUB_not_retried']
assert all(x[k]==0 for k in ['ordinary_GETs','views','explicit_text_extraction','native_DCS_CATMuS_protected_body_reads','new_native_images'])
for tag in ['registration','evidence_freeze']:
    g=read('logs/storage_resume_2026_10_03/LR128_'+tag+'_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_PROVENANCE',P1a=s['P1a'],P1b=s['P1b'],P2a=s['P2a'],P2b=s['P2b'],checked_bindings=len(b),anchors=20,searches=2,opens_clicks=4,views=0,scope_closed=True,producer_imports=False,external_peer_review=False,limits='Frozen metadata/selection/count/anchor checks only, not book completeness, accurate historical authorship or original glyph/rule certification.')
with (R/'results/LR128/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(v))
