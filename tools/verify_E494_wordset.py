from pathlib import Path
import sys,time,gzip,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unit_expansion_dictionary_on_demand import infer_on_demand
p=load('data/metadata/E494_preregistration.json');f=load('data/metadata/E494_output_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);start=time.monotonic();source=json.loads(gzip.decompress(Path(p['source']).read_bytes()).decode('utf8'))['views']['BASE_MARK'];oldlimit=sys.getrecursionlimit();assert sum(len(row)+2 for row in source['encoded'])+50<11000;sys.setrecursionlimit(12000);nodes=0;checks=0;keys=0;wordkeychecks=0
try:
 for i in range(3):
  assert time.monotonic()-start<600;c=load('results/E494/v1/case_'+str(i)+'.json');inp=c['input'];r=c['result'];assert inp['encoded']==source['encoded'];truth=[[u,source['key'][u]] for u in sorted(set(u for row in source['encoded'] for u in row))];assert inp['actual_observed_key']==truth and inp['actual_plaintext']==[''.join(source['key'][u] for u in row) for row in source['encoded']]
  assert infer_on_demand(inp['encoded'],inp['vocabulary'],**p['bounds'])==r
  if inp['arm']=='FULL_SOURCE_DICTIONARY' and r['status']=='COMPLETE':assert truth in r['solutions']
  for solution in r['solutions']:
   k=dict(solution);assert set(k)==set(dict(truth)) and len(k)==len(set(k.values())) and all(1<=len(v)<=16 for v in k.values())
   for row in inp['encoded']:assert ''.join(k[u] for u in row) in inp['vocabulary'];wordkeychecks+=1
   keys+=1
  actualfit=all(w in inp['vocabulary'] for w in inp['actual_plaintext']);assert c['checks']['actual_key_fits_assumed_vocabulary']==actualfit and c['checks']['actual_key_returned']==(truth in r['solutions'])
  if inp['arm']=='REMOVE_FIRST_TRUE_WORD':assert inp['actual_plaintext'][0] not in inp['vocabulary'] and truth not in r['solutions']
  nodes+=r['nodes'];checks+=r['word_checks'];print(dict(case=i,exact_recursive_implementation_replay=True),flush=True)
finally:sys.setrecursionlimit(oldlimit)
dump(Path('results/E494/v1/independent_recursive_audit.json'),dict(status='pass',cases=3,nodes_replayed=nodes,word_checks_replayed=checks,keys_checked=keys,word_key_memberships_checked=wordkeychecks,audit_worker_recursion_limit=12000,prior_limit_restored=oldlimit,independent_recursive_vs_CPS_implementations=True,same_search_design=True,body_seconds=time.monotonic()-start))
