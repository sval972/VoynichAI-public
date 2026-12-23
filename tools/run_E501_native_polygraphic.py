from pathlib import Path
import sys,time,subprocess,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.source_route_adapter import route_matrix,encode_routes
from src.statistics.unit_expansion_dictionary_forward import infer_forward
p=load('data/metadata/E501_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E501/v1');o.mkdir(parents=True,exist_ok=True);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_source_route_adapter','tests.test_unit_expansion_dictionary_forward_v2'],capture_output=True,text=True)
if not (o/'fixtures.stderr.txt').exists():(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8')
assert q.returncode==0 and 'Ran 23 tests' in q.stderr
sources=load('results/E413/v1/source_relations.json');v=load('results/E377/v1/fitting_vocabularies.json');cells=[];inputs=[];signatures={}
for si,s in enumerate(sources):
 assert s['source']==p['sources'][si]
 for ri,routes in enumerate(route_matrix(s,p['queries'])):
  for direction in p['directions']:
   adapted=encode_routes(routes,direction)
   for view in p['views']:
    inp=dict(**adapted,vocabulary_view=view,vocabulary=[x['word'] for x in v[view]])
    signature=json.dumps(inp,ensure_ascii=False,sort_keys=True)
    if signature not in signatures:signatures[signature]=len(inputs);inputs.append(inp)
    cells.append(dict(source_index=si,source=s['source'],route_index=ri,direction=direction,view=view,input_index=signatures[signature]))
assert len(cells)==p['expected_cells'] and len(inputs)==p['expected_unique_inputs']
for name,value in [('inputs.json',inputs),('source_table_cells.json',cells)]:
 if (o/name).exists():assert load(o/name)==value
 else:dump(o/name,value)
for i,inp in enumerate(inputs):
 dest=o/f'case_{i:03d}.json'
 if dest.exists():assert load(dest)['input']==inp;continue
 if time.monotonic()-start>=p['maximum_phase_seconds']:
  print(dict(status='CHECKPOINTED_TIME_TARGET',next_case=i),flush=True);break
 result=infer_forward(inp['encoded'],inp['vocabulary'],**p['bounds'])
 readings=[];vocab=set(inp['vocabulary'])
 for solution in result['solutions']:
  key=dict(solution);assert set(key)==set(range(len(inp['unit_labels']))) and len(key)==len(set(key.values())) and all(1<=len(x)<=16 for x in key.values())
  decoded=[''.join(key[u] for u in row) for row in inp['encoded']];assert all(w in vocab for w in decoded)
  readings.append(dict(code_key=[[inp['unit_labels'][u],value] for u,value in solution],decoded_words=decoded))
 dump(dest,dict(input=inp,result=result,readings=readings))
 dump(o/'checkpoint.json',dict(completed_unique_cases=i+1,total_unique_cases=len(inputs),body_seconds=time.monotonic()-start))
 print(dict(case=i,view=inp['vocabulary_view'],direction=inp['direction'],status=result['status'],keys=result['solutions_found'],nodes=result['nodes']),flush=True)
completed=[load(o/f'case_{i:03d}.json') for i in range(len(inputs)) if (o/f'case_{i:03d}.json').exists()]
summary=dict(status='COMPLETE_EXECUTION' if len(completed)==len(inputs) else 'CHECKPOINTED',completed_unique_cases=len(completed),source_cells=len(cells),unique_inputs=len(inputs),complete_cases=sum(c['result']['status']=='COMPLETE' for c in completed),censored_cases=sum(c['result']['status']=='CENSORED' for c in completed),positive_cases=sum(bool(c['result']['solutions']) for c in completed),keys=sum(c['result']['solutions_found'] for c in completed),body_seconds=time.monotonic()-start,no_translation=True)
if len(completed)==len(inputs) and not (o/'summary.json').exists():dump(o/'summary.json',summary)
print(summary,flush=True)
