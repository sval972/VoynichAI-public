"""Second implementation for literal offsets, read caps and documentary gates."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text(encoding='utf-8'))
reg=load('data/metadata/LR111_preregistration.json')
for p,h in reg['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h
files=sorted((root/'literature/notes/LR111').glob('*.json'))
records=[json.loads(p.read_text(encoding='utf-8')) for p in files]
assert len(records)==4
queries=[q['q'] for r in records for q in r['args'].get('search_query',[])]
assert queries==['"Voss. Lat. Q. 79" Aratea text illustrations labels','site:universiteitleiden.nl Aratea Vossianus 79 digital']
counts={k:sum(len(r['args'].get(k,[])) for r in records) for k in ('search_query','open','click','find')}
assert counts==dict(search_query=2,open=1,click=0,find=2)
assert all(set(r['args'])<=set(counts)|{'response_length'} for r in records)
registered=datetime.fromisoformat(reg['utc'])
for r in records:assert datetime.strptime(r['utc'],'%Y-%m-%d %H:%M:%S UTC').replace(tzinfo=timezone.utc)>registered
f=load('results/LR111/v1/evidence_freeze.json')
for p,b in f['return_bindings'].items():
    assert (root/p).stat().st_size==b['bytes']
    assert hashlib.sha256((root/p).read_bytes()).hexdigest()==b['sha256']
assert len(f['claims'])==9 and len({r['id'] for r in f['claims']})==9
for c in f['claims']:
    body=load(c['source'])['result']
    assert body[c['start']:c['end']]==c['literal']
    assert c['start']==body.find(c['literal']) and c['end']-c['start']==len(c['literal'])
body=records[1]['result']
assert 'Germanicus, Aratea' in body and 'Avienus' in body
assert 'L187@P8:' in body and 'instructions to the illuminator' in body
assert 'L188@P8:' in body and '[arctur]us maior et [mino]r cum serpente' in body
assert 'L189@P8: fol 3v.' in body
assert 'DRACO INTER ARCTOS is depicted with the two bears' in body
assert records[2]['result'].count('No matching text found')==2
# These are not absence tests: the PDF has888 lines, initial returned excerpt ends326.
assert 'Total lines: 888' in body and 'L326@P12:' in body and 'L887' not in body
assert f['P1']==f['P2']=='NOT_READY' and f['no_general_absence_claim']
assert f['physical_views']==f['native_corpus_reads']==0
audit=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',
           P1='NOT_READY',P2='NOT_READY',claims_checked=9,managed_returns=4,
           queries=2,primary_opens=1,finds=2,physical_views=0,
           documentary_instruction_role='QUALIFIED_AUTHOR_ATTRIBUTION',
           source_offsets_checked=True,whole_pdf_read=False,
           exclusive_physical_figure_name_anchor=False,external_peer_review=False,
           mechanical_checks_do_not_certify_historical_role_interpretation=True)
with (root/'results/LR111/v1/independent_audit.json').open('x',encoding='utf-8') as o:
    json.dump(audit,o,indent=2);o.write('\n')
print(json.dumps(audit,indent=2))
