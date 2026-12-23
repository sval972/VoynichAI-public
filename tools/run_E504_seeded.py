from pathlib import Path
from itertools import product,permutations
import sys,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.unit_expansion_dictionary_seeded import infer_seeded_forward
p=load('data/metadata/E504_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E504/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_unit_expansion_dictionary_seeded'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 12 tests' in q.stderr
regressions=[]
for c in load('results/E497/v2/cases.json'):
 b=dict(max_expansion=2,max_nodes=10000,max_word_checks=10000,max_solutions=100,max_gate_calls=10000,gate_cache_entries=20000)
 # Preserve the exact original qualification bounds, not the native budgets.
 b=load('data/metadata/E497_preregistration.json')['bounds'];b.update(c.get('overrides',{}));r=infer_seeded_forward(**c['input'],**b);assert r==c['result'];regressions.append(r)
dump(o/'empty_seed_regressions.json',regressions)
values=[''.join(s) for n in p['expansion_lengths'] for s in product(p['alphabet'],repeat=n)];cases=[];codebooks=0
for encoded in p['encoded_cases']:
 units=sorted({u for row in encoded for u in row});seeds=[{}]+[{u:value} for u in units for value in values]
 for spec in p['dictionary_cases']:
  words=[''.join(s) for n in range(1,9) for s in product('ab',repeat=n)] if spec==['ALL_BINARY_LENGTHS_1_TO_8'] else spec
  allkeys=[]
  for vals in permutations(values,len(units)):
   codebooks+=1;k=dict(zip(units,vals))
   if all(''.join(k[u] for u in row) in words for row in encoded):allkeys.append(k)
  for seed in seeds:
   r=infer_seeded_forward(encoded,words,initial_key=seed,**p['bounds']);expected={tuple(sorted(k.items())) for k in allkeys if all(k[u]==value for u,value in seed.items())};actual={tuple((u,value) for u,value in solution) for solution in r['solutions']};assert r['status']=='COMPLETE' and actual==expected
   cases.append(dict(input=dict(encoded=encoded,vocabulary=words,initial_key=sorted(seed.items())),result=r))
dump(o/'finite_cases.json',cases)
caps=[]
for overrides in [dict(max_nodes=1),dict(max_word_checks=1),dict(max_gate_calls=1),dict(max_solutions=1)]:
 inp=dict(encoded=[[0,1],[0,2]],vocabulary=['ab','ac','ba','bc'],initial_key=[[0,'a']]);r=infer_seeded_forward(**inp,**{**p['bounds'],**overrides});assert r['status']=='CENSORED';caps.append(dict(input=inp,overrides=overrides,result=r))
dump(o/'cap_cases.json',caps);dump(o/'summary.json',dict(status='pass_execution',finite_cases=len(cases),complete_codebooks=codebooks,empty_seed_regressions=len(regressions),cap_cases=4,body_seconds=time.monotonic()-start,no_native_inputs=True))
