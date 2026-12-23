from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR138_policy import decision,first
from tools.audit_LR138_final import reference,reference_first
p=R/'literature/notes/LR138/candidate_decisions.json';v=json.loads(p.read_text());cs=v['candidates']
assert first(cs)==reference_first(cs)==v['selected_candidate_indices']
last=-1
for c in cs:
    assert decision(c)==reference(c)==c['decision']
    s=json.loads((R/c['source_note']).read_text())['result'];a=c['excerpt_start'];b=c['excerpt_end']
    assert a>=last and s[a:b]==c['excerpt'] and c['title'] in c['excerpt'] and c['url'] in c['excerpt'];last=b
assert not list((R/'literature/notes/LR138').glob('*record_return.json'))
o=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',candidates=len(cs),selected=v['selected_candidate_indices'],candidate_decisions_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),before_record_opens=True)
with (R/'results/LR138/v1/candidate_check.json').open('x',encoding='utf8') as f:json.dump(o,f,indent=2);f.write('\n')
print(json.dumps(o))
