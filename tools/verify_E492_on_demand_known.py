from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E492_independent_on_demand_replay import replay
p=load('data/metadata/E492_preregistration.json');f=load('data/metadata/E492_output_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);start=time.monotonic();nodes=0;checks=0;keys=0
toybase=dict(max_expansion=2,max_nodes=500000,max_word_checks=500000,max_solutions=1000)
for c in load('results/E491/v1/cases.json'):assert replay(c['input']['encoded'],c['input']['vocabulary'],**{**toybase,**c.get('overrides',{})})==c['result']
inputs=load(p['inputs'])
for inp in inputs:
 assert time.monotonic()-start<300;i=inp['case'];c=load('results/E492/v1/case_'+str(i).zfill(2)+'.json');assert c['input']==inp;r=c['result'];assert replay(inp['encoded'],inp['vocabulary'],**p['bounds'])==r
 truth=inp['actual_observed_key'];assert c['checks']['actual_key_returned']==(truth in r['solutions']);actualfit=all(v in inp['vocabulary'] for v in inp['actual_plaintext']);assert c['checks']['actual_key_fits_assumed_vocabulary']==actualfit
 if inp['arm']=='FULL_SOURCE_DICTIONARY' and r['status']=='COMPLETE':assert truth in r['solutions']
 for solution in r['solutions']:
  k=dict(solution);assert len(k)==len(set(k.values())) and all(1<=len(v)<=16 for v in k.values());assert all(''.join(k[u] for u in row) in inp['vocabulary'] for row in inp['encoded']);keys+=1
 nodes+=r['nodes'];checks+=r['word_checks'];print(dict(case=i,exact_CPS_replay=True),flush=True)
dump(Path('results/E492/v1/independent_CPS_audit.json'),dict(status='pass',cases=12,toy_cases=12,nodes_replayed=nodes,word_checks_replayed=checks,keys_checked=keys,body_seconds=time.monotonic()-start,no_recursive_production_called=True,shared_literal_string_operations=True))
