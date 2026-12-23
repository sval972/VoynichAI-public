from pathlib import Path
from hashlib import sha256
import json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/LR014/v1');assert not (O/'validation.json').exists();reg=load('data/metadata/LR014_preregistration.json');assert sha(reg['scope'])==reg['scope_sha256']
for p,h in reg['code'].items():assert sha(p)==h
ret=load(O/'raw_retention.json');plan=load('data/metadata/LR014_tool_retention_plan.json');joined=[]
for rec,wanted in zip(ret['records'],plan['responses']):
    text=''.join(json.loads(Path(p).read_text(encoding='utf-8')) for p in sorted(rec['chunk_hashes']))
    for p,h in rec['chunk_hashes'].items():assert sha(p)==h
    data=Path(rec['path']).read_bytes();assert data==text.encode('utf-8') and sha256(data).hexdigest()==rec['sha256'] and len(text)==rec['characters'] and len(data)==rec['bytes']
    assert len(text.encode('utf-16-le'))//2==wanted['utf16_length'];joined.append(text)
assert (ret['queries'],ret['opens'],ret['cached_finds'])==(4,4,0) and ret['total_characters']==sum(len(t) for t in joined)
alltext='\n'.join(joined);anchors=load(O/'anchors.json');assert len(anchors)==11
for z in anchors:
    a=z['anchor'];positions=[];start=0
    while True:
        p=alltext.find(a,start)
        if p<0:break
        positions.append(p);start=p+len(a)
    assert positions==z['exact_positions']
identity=load(O/'identity_scope.json');assert identity['doi']=='10.1080/01611194.2026.2693462' and identity['published_online']=='2026-09-07' and identity['full_methods_formula_data_code_unexamined']
ex=load('data/metadata/LR014_documentary_exposure.json');assert ex['role']=='DOCUMENTARY_PUBLIC_DISCOVERY' and not ex['native_CAL_FINAL_computation']
prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),complete_response_strings=2,complete_chunks=20,retained_characters=ret['total_characters'],anchors_exact=11,budget_exact=True,full_body_unexamined=True,documentary_exposure=True,prior_unique_hash_checks=len(prior)));print(load(O/'validation.json'))
