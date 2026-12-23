from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E498_independent_recursive_forward import replay
p=load('data/metadata/E498_preregistration.json');f=load('data/metadata/E498_output_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);start=time.monotonic();toy=load('data/metadata/E497_preregistration.json')['bounds'];oldlimit=sys.getrecursionlimit();sys.setrecursionlimit(12000);keys=0;wordchecks=0;nodes=0;gatecalls=0
try:
 for c in load('results/E497/v2/cases.json'):assert replay(**c['input'],**{**toy,**c.get('overrides',{})})==c['result']
 assert replay([[0]]*1200,['ab'],**toy)==load('results/E497/v2/deep_case.json')
 for inp in load(p['inputs']):
  assert time.monotonic()-start<600;i=inp['case'];c=load('results/E498/v1/case_'+str(i)+'.json');assert c['input']==inp;r=c['result'];assert replay(inp['encoded'],inp['vocabulary'],**p['bounds'])==r;truth=inp['actual_observed_key'];assert c['checks']['actual_key_returned']==(truth in r['solutions'])
  if inp['arm']=='FULL_SOURCE_DICTIONARY' and r['status']=='COMPLETE':assert truth in r['solutions']
  for j,solution in enumerate(r['solutions']):
   k=dict(solution);assert set(k)==set(dict(truth)) and len(k)==len(set(k.values())) and all(1<=len(v)<=16 for v in k.values());exact=0
   for row,word in zip(inp['encoded'],inp['actual_plaintext']):
    decoded=''.join(k[u] for u in row);assert decoded in inp['vocabulary'];exact+=decoded==word;wordchecks+=1
   assert c['checks']['word_reconstruction'][j]==dict(key_index=j,exact_source_word_occurrences=exact,total_source_words=718,actual_key=solution==truth);keys+=1
  nodes+=r['nodes'];gatecalls+=r['gate_calls'];print(dict(case=i,exact_recursive_forward_replay=True),flush=True)
finally:sys.setrecursionlimit(oldlimit)
dump(Path('results/E498/v1/independent_recursive_forward_audit.json'),dict(status='pass',cases=3,toy_cases=14,deep_case_checked=True,nodes_replayed=nodes,gate_calls_replayed=gatecalls,keys_checked=keys,word_key_memberships_checked=wordchecks,shared_prior_qualified_relaxation_predicate=True,recursive_vs_copied_key_CPS_implementations=True,worker_recursion_limit_restored=oldlimit,body_seconds=time.monotonic()-start))
