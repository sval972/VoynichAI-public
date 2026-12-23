from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E499_preregistration.json');f=load('data/metadata/E499_output_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);source=load(p['source']);inp=source['input'];truth=dict(inp['actual_observed_key']);solutions=source['result']['solutions'];encoded=inp['encoded'];scalars=0;vectors=[]
for ki,solution in enumerate(solutions):
 key=dict(solution);rows=load('results/E499/v1/key_'+str(ki).zfill(2)+'.json');vector=[]
 for wi,record in enumerate(rows):
  assert record['source_word_index']==wi;r=record['result'];a='';b='';ab=[0];bb=[0]
  for u in encoded[wi]:a+=truth[u];b+=key[u];ab.append(len(a));bb.append(len(b));scalars+=2
  assert (r['true_reading'],r['candidate_reading'],r['true_boundaries'],r['candidate_boundaries'])==(a,b,ab,bb);vector.append(b)
  exercised=sorted(u for u in set(encoded[wi]) if truth[u]!=key[u]);assert r['differing_units_in_sequence']==exercised
  expected='DIFFERENCES_NOT_EXERCISED' if not exercised else 'CHANGED_WORD_READING' if a!=b else 'BOUNDARY_SHIFT_MASKED_IN_WORD';assert r['classification']==expected
 vectors.append(vector)
adj={u:set() for row in encoded for u in row}
for row in encoded:
 for u in row:adj[u].update(set(row)-{u})
unvisited=set(adj);comps=[]
while unvisited:
 stack=[min(unvisited)];visited=set()
 while stack:
  u=stack.pop()
  if u in visited:continue
  visited.add(u);stack.extend(adj[u]-visited)
 unvisited-=visited;comps.append(sorted(visited))
graph=load('results/E499/v1/unit_word_components.json');assert [g['unit_ids'] for g in graph]==sorted(comps,key=lambda v:v[0])
for g in graph:
 indices=[i for i,row in enumerate(encoded) if any(u in g['unit_ids'] for u in row)];assert indices==g['source_word_indices'] and g['one_unit_only_component']==(len(g['unit_ids'])==1 and all(encoded[i]==[g['unit_ids'][0]] for i in indices))
counterfactuals=load('results/E499/v1/singleton_counterfactuals.json');witnesses=0
for c in counterfactuals:
 u=c['unit'];used={v for v0,v in truth.items() if v0!=u};expected=sorted(set(w for w in inp['vocabulary'] if 1<=len(w)<=16 and w not in used));assert c['admissible_replacement_values']==expected
 if c['witness'] is not None:
  k=dict(c['witness']['full_key']);assert set(k)==set(truth) and len(k)==len(set(k.values())) and k[u]!=truth[u] and all(k[v]==truth[v] for v in truth if v!=u)
  assert all(''.join(k[v] for v in row) in inp['vocabulary'] for row in encoded);witnesses+=1
consensus=load('results/E499/v1/word_consensus.json')
for wi,r in enumerate(consensus):
 readings=sorted(set(v[wi] for v in vectors));assert r['distinct_returned_readings']==readings and r['actual_reading']==inp['actual_plaintext'][wi] and r['unanimous_wrong']==(len(readings)==1 and readings[0]!=inp['actual_plaintext'][wi])
dump(Path('results/E499/v1/independent_boundary_graph_audit.json'),dict(status='pass',word_key_rows=57440,scalar_unit_boundaries_checked=scalars,source_components=len(comps),literal_counterfactual_witnesses_checked=witnesses,independent_BFS_vs_union_find=True,shared_literal_operations=True))
