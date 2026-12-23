from pathlib import Path
import sys,time,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E490_independent_dictionary_replay import replay
p=load('data/metadata/E490_preregistration.json');f=load('data/metadata/E490_output_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);start=time.monotonic();localnodes=0;joinchecks=0;keys=0;rows=0
# Independently qualify the explicit-stack replay on E489's already frozen cases.
base=dict(max_expansion=2,per_crib_nodes=10000,per_crib_solutions=128,local_row_cap=50000,total_crib_nodes=2000000,join_nodes=50000,join_checks=500000,join_solutions=1000)
for c in load('results/E489/v1/cases.json'):
 bounds={**base,**c.get('overrides',{})};assert replay(c['input']['encoded'],c['input']['vocabulary'],bounds)==c['result']
for i in range(12):
 assert time.monotonic()-start<300;c=load('results/E490/v1/case_'+str(i).zfill(2)+'.json');inp=c['input'];result=c['result'];actual=replay(inp['encoded'],inp['vocabulary'],p['bounds']);assert actual==result
 truth=inp['actual_observed_key'];key=dict(truth);assert [''.join(key[u] for u in row) for row in inp['encoded']]==inp['actual_plaintext'];assert c['checks']['actual_key_fits_assumed_vocabulary']==all(w in inp['vocabulary'] for w in inp['actual_plaintext'])
 assert c['checks']['actual_key_returned']==(truth in result['solutions'])
 for wi,relation in enumerate(result['relations']):
  localtruth=[[u,key[u]] for u in sorted(set(inp['encoded'][wi]))];assert c['checks']['actual_local_key_present_by_word'][wi]==any(r['key']==localtruth for r in relation)
  for row in relation:
   k=dict(row['key']);assert len(k)==len(set(k.values())) and ''.join(k[u] for u in inp['encoded'][wi])==row['word'] and row['word'] in inp['vocabulary'];rows+=1
 for solution in result['solutions']:
  k=dict(solution);assert len(k)==len(set(k.values())) and all(''.join(k[u] for u in row) in inp['vocabulary'] for row in inp['encoded']);keys+=1
 if inp['arm']=='REMOVE_FIRST_TRUE_WORD':assert inp['actual_plaintext'][0] not in inp['vocabulary'] and truth not in result['solutions']
 if inp['arm']=='FULL_SOURCE_DICTIONARY' and result['status']=='COMPLETE':assert truth in result['solutions']
 localnodes+=result['crib_nodes'];joinchecks+=result['join_checks'];print(dict(case=i,exact_stack_replay=True),flush=True)
dump(Path('results/E490/v1/independent_stack_audit.json'),dict(status='pass',cases=12,toy_replay_cases=13,local_nodes_replayed=localnodes,join_checks_replayed=joinchecks,local_rows_checked=rows,keys_checked=keys,body_seconds=time.monotonic()-start,no_crib_or_production_solver_called=True,shared_literal_string_operators=True))
