from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E780_phaseA_contract import validate
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
for n in ['preregistration','phaseA_code_freeze']:
    for p,h in read(f'data/metadata/E780_{n}.json')['bindings'].items():assert sha(p)==h,p
l=read('literature/notes/E780/phaseA_ledger.json');validate(l['calls'],read('data/metadata/E780_preregistration.json')['phase_A_initial_arguments'])
for a in l['anchors']:assert read(a['source'])['result'][a['start']:a['end']]==a['literal']
assert not (R/'data/raw/external_methods/E780').exists()
paths=sorted(p.relative_to(R).as_posix() for p in (R/'literature/notes/E780').glob('*.json'))
v=dict(utc=datetime.now(timezone.utc).isoformat(),preparation_closed=True,actual_data_requests=0,selection=l,bindings={p:sha(p) for p in paths})
with (R/'results/E780/v1/phaseA_evidence_freeze.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(dict(phaseA_frozen=len(paths),phaseA_ready=l['phaseA_ready'],actual_API_GETs=0)))
