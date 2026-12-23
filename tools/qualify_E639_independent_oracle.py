from pathlib import Path
import sys,time,gzip,json,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E639_independent_sparse_oracle import decide_sparse_oracle
p=load('data/metadata/E639_preregistration.json');verify_bindings(p['bindings']);start=time.monotonic();counts=collections.Counter();questions=0
for path in load('results/E637/v1/summary.json')['batches']:
    with gzip.open(path,'rt',encoding='utf8') as f:
        for line in f:
            c=json.loads(line);s=c['table_spec']
            for K in [0,1]:
                r=decide_sparse_oracle(s['unit_inventory'],s['atom_alphabet'],s['groups'],K);assert r['status']==c['results_by_K'][str(K)]['status'];counts[r['status']]+=1;questions+=1
                if r['status']=='POSSIBLE':
                    key=dict(r['full_key']);assert set(key)==set(s['unit_inventory']) and len(key)==len(set(key.values())) and sum(len(v)==2 for v in key.values())<=K and all(any(all(key[u]==v for u,v in row) for row in g) for g in s['groups'])
    assert time.monotonic()-start<1200
assert questions==21392;out=Path('results/E639/v1/QUAL');out.mkdir(parents=True,exist_ok=False);dump(out/'independent_oracle_qualification.json',dict(status='pass_all_E637_independently_audited_sourcefree_truth',all_complete=True,questions=questions,counts=dict(counts),no_real_table_search=True,seconds=time.monotonic()-start));print(dict(status='QUALIFIED',questions=questions,seconds=time.monotonic()-start))
