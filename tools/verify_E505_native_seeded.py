from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E504_independent_recursive_seeded import replay_seeded
p=load('data/metadata/E505_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E505_output_binding_v1.json')['bindings']);o=Path('results/E505/v1');start=time.monotonic();inputs=load('results/E501/v1/inputs.json');audits=[]
for i,inp in enumerate(inputs):
 dest=o/f'audit_input_{i:03d}.json'
 if dest.exists():audits.append(load(dest));continue
 record=load(o/f'input_{i:03d}.json');gatecase=load('results/E503/v1/'+inp['vocabulary_view']+'_'+inp['direction']+'.json');gate=[r for r in gatecase['runs'] if r['input_index']==i][0];core=load('results/E502/v1/'+inp['vocabulary_view']+'_'+inp['direction']+'.json');assert record['surviving_core_keys']==gate['relaxed_surviving_core_keys'];results=[];memberships=0
 for ki,path in zip(record['surviving_core_keys'],record['seed_result_paths']):
  if time.monotonic()-start>=p['maximum_phase_seconds']:print(dict(status='CHECKPOINTED_TIME_TARGET',input_index=i),flush=True);exit()
  c=load(path);seed={inp['unit_labels'].index(p['core_code_labels'][u]):value for u,value in core['result']['solutions'][ki]['key']};assert c['initial_key']==[list(z) for z in sorted(seed.items())] and c['input_index']==i and c['core_key_index']==ki
  ad=o/f'audit_seed_{i:03d}_{ki:04d}.json'
  if not ad.exists():
   r=replay_seeded(inp['encoded'],inp['vocabulary'],initial_key=seed,**p['bounds']);assert r==c['result'];dump(ad,dict(input_index=i,core_key_index=ki,exact_recursive_replay=True,nodes=r['nodes'],keys=len(r['solutions'])))
  r=c['result'];results.append(r);assert len(c['decoded_readings'])==len(r['solutions'])
  for solution,words in zip(r['solutions'],c['decoded_readings']):
   k=dict(solution);assert set(k)==set(range(len(inp['unit_labels']))) and len(k)==len(set(k.values())) and all(k[u]==value for u,value in seed.items()) and all(1<=len(v)<=16 for v in k.values());decoded=[''.join(k[u] for u in row) for row in inp['encoded']];assert decoded==words and all(w in inp['vocabulary'] for w in decoded);memberships+=6
 assert len(record['seed_result_paths'])==len(record['surviving_core_keys']);complete=all(r['status']=='COMPLETE' for r in results);solutions=[sol for r in results for sol in r['solutions']];assert record['status']==('COMPLETE' if complete else 'CENSORED') and record['solutions']==solutions and record['solutions_found']==len(solutions)
 old=load(f'results/E501/v1/case_{i:03d}.json')['result'];assert record['original_E501_status']==old['status']
 if old['status']=='COMPLETE':assert complete and {tuple(map(tuple,sol)) for sol in solutions}=={tuple(map(tuple,sol)) for sol in old['solutions']}
 a=dict(input_index=i,seeded_cases=len(results),nodes=sum(r['nodes'] for r in results),keys=len(solutions),memberships=memberships);dump(dest,a);audits.append(a);print(a,flush=True)
cells=load('results/E501/v1/source_table_cells.json');results=load(o/'source_table_results.json');assert len(cells)==len(results)==256
for cell,result in zip(cells,results):
 record=load(o/f"input_{cell['input_index']:03d}.json");assert result==dict(**cell,status=record['status'],solutions_found=record['solutions_found'])
dump(o/'independent_seeded_matrix_audit.json',dict(status='pass',unique_inputs=128,source_cells=256,seeded_cases=sum(a['seeded_cases'] for a in audits),nodes_replayed=sum(a['nodes'] for a in audits),keys_checked=sum(a['keys'] for a in audits),word_memberships=sum(a['memberships'] for a in audits),shared_qualified_predicate=True,body_seconds=time.monotonic()-start))
