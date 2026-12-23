from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,ast
root=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
def read(p):return json.loads((root/p).read_text())
q=read('results/E768/v1/policy_qualification_v2.json');t=read('results/E768/v1/transport_qualification.json')
assert q['status']==t['status']=='PASS' and q['source_free_cases']==25 and t['source_free_cases']==15
assert not (root/'results/E768/v1/admission').exists()
controls=read('data/metadata/E768_source_free_controls_v2.json')
assert sha('data/metadata/E768_source_free_controls_v2.json')==q['source_controls_sha256']
for p,h in dict(controls['bindings'],**t['bindings']).items():assert sha(p)==h,p
paths=list(controls['bindings'])+list(t['bindings'])+['data/metadata/E768_source_free_controls.json','data/metadata/E768_source_free_controls_v2.json',
    'tools/qualify_E768_policy.py','tools/qualify_E768_policy_v2.py','results/E768/v1/policy_qualification_v2.json',
    'results/E768/v1/transport_qualification.json','data/metadata/E768_preregistration.json',
    'src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py','tools/run_with_storage_base_guard_v4.py']
for p in set(paths):
    if p.endswith('.py'):ast.parse((root/p).read_text(),filename=p)
r=dict(utc=datetime.now(timezone.utc).isoformat(),before_GET=True,source_free_policy_cases=25,source_free_transport_cases=15,
    failed_v1_preserved=True,bindings={p:sha(p) for p in sorted(set(paths))})
with (root/'data/metadata/E768_code_freeze.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(status='FROZEN_BEFORE_GET',paths=len(r['bindings']))))
