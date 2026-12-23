from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E246/v1');reg=load('data/metadata/E246_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (O/'requests.json').exists();requests=load('results/E236/v1/requests.json');truth=load('results/E236/v1/audit_only_truth.json');common=load('results/E236/v1/common_random_starts.json');selected=[]
for lang in ('LA','EN'):
    i=next(i for i,tr in enumerate(truth) if(tr['language'],tr['kind'],tr['rate'])==(lang,'natural','0.03'));assert i==(0 if lang=='LA' else 2);pair=next(j for j,tr in enumerate(truth) if tr['source_request_id']==truth[i]['source_request_id'] and tr['rate']=='0');selected.extend((i,pair))
selected.sort();rr=[];ledger=[];starts={}
for i in selected:
    r=dict(requests[i]);r['lengths']=[120]*4;assert all(len(t)==120 for t in truth[i]['truth_streams']);rr.append(r);ledger.append(dict(original_request_index=i,truth=truth[i]));starts[r['request_id']]=common[r['request_id']]
dump(O/'requests.json',rr);dump(O/'audit_only_truth.json',ledger);dump(O/'common_random_starts.json',starts);dump(O/'selection.json',dict(original_request_indices=selected,first_loss_indices=[0,2],source_requests_unchanged_except_lengths=True,extra_oracle_lengths=True));print(dict(status='prepared',requests=4,trials=32))
