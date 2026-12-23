from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text(encoding='utf-8'))
reg=load('data/metadata/LR115_preregistration.json')
for p,h in reg['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
paths=sorted((root/'literature/notes/LR115').glob('[0-9][0-9]_*.json'));rr=[json.loads(p.read_text(encoding='utf-8')) for p in paths]
assert len(rr)==5
counts={k:sum(len(r['args'].get(k,[])) for r in rr) for k in ['search_query','open','click','find']}
assert counts==dict(search_query=2,open=4,click=1,find=0)
queries=[q['q'] for r in rr for q in r['args'].get('search_query',[])]
assert queries==['"Zwei Stenographiesysteme des späteren Mittelalters" Mentz','"John of Tilbury" shorthand system']
for r in rr:
    assert set(r['args'])<=set(counts)|{'response_length'}
    assert datetime.strptime(r['utc'],'%Y-%m-%d %H:%M:%S UTC').replace(tzinfo=timezone.utc)>datetime.fromisoformat(reg['utc'])
f=load('results/LR115/v1/evidence_freeze.json')
for p,b in f['bindings'].items():assert (root/p).stat().st_size==b['bytes'] and hashlib.sha256((root/p).read_bytes()).hexdigest()==b['sha256']
assert len(f['claims'])==9
for c in f['claims']:
    source=load(c['source'])['result'];assert source[c['start']:c['end']]==c['literal'] and source.find(c['literal'])==c['start']
assert 'Total lines: 0' in rr[1]['result'] and 'Number of pages: 41' in rr[1]['result']
assert 'Image: Page 46' in rr[1]['result'] and 'categorically disagreed' in rr[1]['result']
assert '(403) Forbidden' in rr[3]['result']
assert 'pdf-3.png' in rr[4]['result'] and 'Number of pages:' not in rr[4]['result']
assert 'L74:     English' in rr[3]['result'] and 'in Latin.' in rr[3]['result']
assert f['P1']=='NOT_READY_NO_QUALIFIED_RULE' and f['P2']=='PASS_CATALOGUE_WITNESS_ONLY' and f['P3']=='NOT_READY'
audit=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',P1=f['P1'],P2=f['P2'],P3=f['P3'],
           queries=2,opens_or_clicks=5,finds=0,managed_calls=5,source_spans_checked=9,
           witness_metadata_not_original_pixel_truth=True,attribution_disagreement_preserved=True,
           language_field_conflict_preserved=True,whole_primary_article_read=False,
           no_images_or_corpus_or_rule_execution=True,producer_imports=False,external_peer_review=False)
with (root/'results/LR115/v1/independent_audit.json').open('x',encoding='utf-8') as out:json.dump(audit,out,indent=2);out.write('\n')
print(json.dumps(audit,indent=2))
