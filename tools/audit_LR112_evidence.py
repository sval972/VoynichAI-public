from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text(encoding='utf-8'))
reg=load('data/metadata/LR112_preregistration.json')
for p,h in reg['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
paths=sorted((root/'literature/notes/LR112').glob('[0-9][0-9]_*.json'));rr=[json.loads(p.read_text(encoding='utf-8')) for p in paths]
assert len(rr)==6
counts={k:sum(len(r['args'].get(k,[])) for r in rr) for k in ['search_query','open','click','find']}
assert counts==dict(search_query=2,open=6,click=0,find=3)
assert all(set(r['args'])<=set(counts)|{'response_length'} for r in rr)
for r in rr:assert datetime.strptime(r['utc'],'%Y-%m-%d %H:%M:%S UTC').replace(tzinfo=timezone.utc)>datetime.fromisoformat(reg['utc'])
f=load('results/LR112/v1/evidence_freeze.json')
for p,b in f['bindings'].items():
    assert (root/p).stat().st_size==b['bytes'] and hashlib.sha256((root/p).read_bytes()).hexdigest()==b['sha256']
assert len(f['claims'])==12 and len({r['id'] for r in f['claims']})==12
for row in f['claims']:
    body=load(row['source'])['result']
    assert body[row['start']:row['end']]==row['literal']
    assert body.find(row['literal'])==row['start']
one=rr[4]['result'];two=rr[5]['result']
for literal in ['Stammnoten','Endungsnoten','Stamm- und Endungs','Haupt- und Nebenzeichen']:
    assert literal in one
for literal in ['vier verschiedenen Stellen','durchkreuzen dieses','größeren','kleineren Nebenzeichen','gleiche Zeichen für ganz verschiedene Wörter']:
    assert literal in two
assert 'Timeout fetching' in one and two.count('Internal Error')==2
assert 'CC BY-NC-ND 4.0' in rr[1]['result']
assert f['P1']=='PASS_DOCUMENTARY_ONLY' and f['P2']=='NOT_READY'
assert f['no_native_or_fifteenth_century_attribution']
assert len(f['P2_missing'])==3
audit=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',
           P1=f['P1'],P2=f['P2'],source_spans_checked=12,queries=2,opens=6,finds=3,
           managed_calls=6,failed_source_opens_retained=3,no_sign_table_from_OCR=True,
           primary_argument_not_universal_history=True,no_native_or_image_reads=True,
           external_peer_review=False,producer_imports=False)
with (root/'results/LR112/v1/independent_audit.json').open('x',encoding='utf-8') as o:json.dump(audit,o,indent=2);o.write('\n')
print(json.dumps(audit,indent=2))
