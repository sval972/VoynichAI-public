from pathlib import Path
from itertools import product
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E498_independent_recursive_forward import replay
p=load('data/metadata/E501_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E501_output_binding_v1.json')['bindings']);o=Path('results/E501/v1');start=time.monotonic();inputs=load(o/'inputs.json');cells=load(o/'source_table_cells.json');graphs=load('results/E413/v1/source_relations.json');voc=load('results/E377/v1/fitting_vocabularies.json')
expected=[]
for si,source in enumerate(graphs):
 rules=source['all_rules'];alts=[]
 for word in p['queries']:
  routes=[]
  def visit(pos,path):
   if pos==len(word):routes.append(path);return
   for rule in rules:
    if rule['spelling'] and word.startswith(rule['spelling'],pos):visit(pos+len(rule['spelling']),path+[rule['code']])
  visit(0,[]);stored=[g for g in source['graphs'] if g['word']==word][0]['result']['code_sequences'];assert sorted(routes)==sorted(stored);alts.append(stored)
 for ri,rows in enumerate(product(*alts)):
  labels=sorted(set(u for row in rows for u in row))
  for direction in p['directions']:
   oriented=[list(row)[::1 if direction=='FORWARD' else -1] for row in rows];encoded=[[labels.index(u) for u in row] for row in oriented]
   for view in p['views']:
    expected.append((si,ri,direction,view,dict(unit_labels=labels,code_routes=[list(row) for row in rows],oriented_code_routes=oriented,encoded=encoded,direction=direction,vocabulary_view=view,vocabulary=[z['word'] for z in voc[view]])))
assert len(cells)==len(expected)==256
for cell,(si,ri,direction,view,inp) in zip(cells,expected):
 assert cell==dict(source_index=si,source=p['sources'][si],route_index=ri,direction=direction,view=view,input_index=cell['input_index']) and inputs[cell['input_index']]==inp
assert set(c['input_index'] for c in cells)==set(range(128))
done=[]
for i,inp in enumerate(inputs):
 dest=o/f'audit_case_{i:03d}.json'
 if dest.exists():done.append(load(dest));continue
 if time.monotonic()-start>=p['maximum_phase_seconds']:break
 c=load(o/f'case_{i:03d}.json');assert c['input']==inp;r=c['result'];assert replay(inp['encoded'],inp['vocabulary'],**p['bounds'])==r
 memberships=0
 for solution,reading in zip(r['solutions'],c['readings']):
  key=dict(solution);assert len(key)==len(inp['unit_labels'])==len(set(key.values())) and all(1<=len(value)<=16 for value in key.values())
  words=[''.join(key[u] for u in row) for row in inp['encoded']];assert words==reading['decoded_words'] and all(w in inp['vocabulary'] for w in words)
  assert reading['code_key']==[[inp['unit_labels'][u],value] for u,value in solution];memberships+=len(words)
 assert len(r['solutions'])==len(c['readings'])
 a=dict(case=i,exact_recursive_replay=True,nodes=r['nodes'],gate_calls=r['gate_calls'],keys=len(r['solutions']),memberships=memberships);dump(dest,a);done.append(a);print(a,flush=True)
if len(done)==128:
 dest=o/'independent_audit.json';assert not dest.exists();dump(dest,dict(status='pass',source_cells=256,unique_cases=128,keys=sum(a['keys'] for a in done),word_memberships=sum(a['memberships'] for a in done),nodes_replayed=sum(a['nodes'] for a in done),gate_calls_replayed=sum(a['gate_calls'] for a in done),all_rules_route_reconstruction=True,no_adapter_imported=True,shared_previously_qualified_relaxation_predicate=True,body_seconds=time.monotonic()-start))
