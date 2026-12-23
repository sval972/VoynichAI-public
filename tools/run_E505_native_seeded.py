from pathlib import Path
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unit_expansion_dictionary_seeded import infer_seeded_forward
p=load('data/metadata/E505_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E505/v1');o.mkdir(parents=True,exist_ok=True);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_unit_expansion_dictionary_seeded'],capture_output=True,text=True)
if not (o/'fixtures.stderr.txt').exists():(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8')
assert q.returncode==0 and 'Ran 12 tests' in q.stderr
inputs=load('results/E501/v1/inputs.json');gate={r['input_index']:r for v in p['views'] for d in p['directions'] for r in load('results/E503/v1/'+v+'_'+d+'.json')['runs']};assert len(inputs)==128 and sum(len(r['relaxed_surviving_core_keys']) for r in gate.values())==700
for i,inp in enumerate(inputs):
 dest=o/f'input_{i:03d}.json'
 if dest.exists():continue
 core=load('results/E502/v1/'+inp['vocabulary_view']+'_'+inp['direction']+'.json');survivors=gate[i]['relaxed_surviving_core_keys'];refs=[];results=[];all_readings=[]
 for ki in survivors:
  if time.monotonic()-start>=p['maximum_phase_seconds']:print(dict(status='CHECKPOINTED_TIME_TARGET',input_index=i,next_core=ki),flush=True);exit()
  sd=o/f'seed_{i:03d}_{ki:04d}.json';seed={inp['unit_labels'].index(p['core_code_labels'][u]):value for u,value in core['result']['solutions'][ki]['key']}
  if sd.exists():c=load(sd);assert c['initial_key']==[list(z) for z in sorted(seed.items())]
  else:
   r=infer_seeded_forward(inp['encoded'],inp['vocabulary'],initial_key=seed,**p['bounds']);readings=[]
   for solution in r['solutions']:
    k=dict(solution);assert set(k)==set(range(len(inp['unit_labels']))) and all(k[u]==value for u,value in seed.items()) and len(k)==len(set(k.values())) and all(1<=len(value)<=16 for value in k.values());words=[''.join(k[u] for u in row) for row in inp['encoded']];assert all(w in inp['vocabulary'] for w in words);readings.append(words)
   c=dict(input_index=i,core_key_index=ki,initial_key=sorted(seed.items()),result=r,decoded_readings=readings);dump(sd,c)
  results.append(c['result']);refs.append(sd.as_posix());all_readings.extend(c['decoded_readings'])
 complete=all(r['status']=='COMPLETE' for r in results);solutions=[sol for r in results for sol in r['solutions']];signatures={tuple((u,value) for u,value in sol) for sol in solutions};assert len(signatures)==len(solutions)
 old=load(f'results/E501/v1/case_{i:03d}.json')['result']
 if old['status']=='COMPLETE':assert complete and signatures=={tuple((u,value) for u,value in sol) for sol in old['solutions']}
 record=dict(input_index=i,status='COMPLETE' if complete else 'CENSORED',surviving_core_keys=survivors,seed_result_paths=refs,solutions=solutions,decoded_readings=all_readings,solutions_found=len(solutions),nodes=sum(r['nodes'] for r in results),word_checks=sum(r['word_checks'] for r in results),gate_calls=sum(r['gate_calls'] for r in results),original_E501_status=old['status'],complete_from_core_gate_zero=not survivors)
 dump(dest,record);dump(o/'checkpoint.json',dict(completed_inputs=i+1,total_inputs=128,body_seconds=time.monotonic()-start));print({k:record[k] for k in ['input_index','status','solutions_found','nodes','original_E501_status']},flush=True)
records=[load(o/f'input_{i:03d}.json') for i in range(128)];cells=load('results/E501/v1/source_table_cells.json');dump(o/'source_table_results.json',[dict(**cell,status=records[cell['input_index']]['status'],solutions_found=records[cell['input_index']]['solutions_found']) for cell in cells])
dump(o/'summary.json',dict(status='COMPLETE_EXECUTION',unique_inputs=128,source_table_cells=256,seeded_cases=sum(len(r['seed_result_paths']) for r in records),complete_inputs=sum(r['status']=='COMPLETE' for r in records),censored_inputs=sum(r['status']=='CENSORED' for r in records),positive_inputs=sum(bool(r['solutions']) for r in records),keys=sum(r['solutions_found'] for r in records),new_complete_formerly_censored=sum(r['status']=='COMPLETE' and r['original_E501_status']=='CENSORED' for r in records),nodes=sum(r['nodes'] for r in records),body_seconds=time.monotonic()-start,no_translation=True))
