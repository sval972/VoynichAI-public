from pathlib import Path
from hashlib import sha256
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E216_channel_helpers import books
from tools.E246_supplied_length_key_helpers import validate
O=Path('results/E259/v1');reg=load('data/metadata/E259_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'requests.json').exists();letters=load('results/E218/v1/letters.json');rank={a:i for i,a in enumerate(letters)};book=books()['v2'];cases=load('results/E243/v1/cases.json');common=load('results/E226/v1/common_random_starts.json');prepared=[]
keys=[tr for tr in load('results/E223/v1/audit_only_truth.json') if tr['size']=='POOLED' and tr['kind']=='natural'];assert len(keys)==8
for tr in keys:
    perm=tr['plaintext_to_symbol'];basis={g:sorted(''.join(letters[perm[rank[a]]] for a in p) for p in ps) for g,ps in book.items()}
    for rate in ('0','0.03'):
        source=[c for c in cases if(c['message']['language'],c['message']['kind'],c['rate'])==(tr['language'],'shuffled',rate)];assert len(source)==4 and len({c['message']['group'] for c in source})==4
        rid=sha256(f"E259_shuffled|{tr['request_id']}|{rate}".encode()).hexdigest()[:24];r=dict(request_id=rid,book=basis,streams=[c['tokens'] for c in source],rate=rate,lengths=[120]*4);validate(r,letters)
        texts=[c['message']['truth'] for c in source];assert all(len(t)==120 for t in texts);observed=sorted({perm[rank[a]] for t in texts for a in t})
        ledger=dict(request_id=rid,source_key_request_id=tr['request_id'],language=tr['language'],kind='shuffled',replicate=tr['replicate'],rate=rate,source_case_ids=[c['case_id'] for c in source],source_files=[c['original_source_file'] for c in source],source_sha256=[c['original_source_sha256'] for c in source],source_units=[c['original_source_unit'] for c in source],source_message_ids=[c['message']['message_id'] for c in source],source_groups=[c['message']['group'] for c in source],truth_streams=texts,truth_key=tr['truth_key'],plaintext_to_symbol=perm,truth_observed_symbols=observed,role='AUDIT_ONLY_NOT_SOLVER_INPUT')
        prepared.append((r,ledger,common[tr['request_id']]))
prepared.sort(key=lambda z:z[0]['request_id']);assert len(prepared)==16 and len({r['request_id'] for r,tr,c in prepared})==16
dump(O/'requests.json',[r for r,tr,c in prepared]);dump(O/'audit_only_truth.json',[tr for r,tr,c in prepared]);dump(O/'common_random_starts.json',{r['request_id']:c for r,tr,c in prepared});dump(O/'interface_freeze.json',dict(requests=16,trials=128,distinct_passages=8,previously_exposed_adaptive=True,lengths_supplied=True,no_source_key_truth_group_solver_fields=True,original_streams_not_reencoded=True,requests_sha256=sha(O/'requests.json'),truth_sha256=sha(O/'audit_only_truth.json'),random_sha256=sha(O/'common_random_starts.json')));print(dict(status='prepared',requests=16,trials=128))
