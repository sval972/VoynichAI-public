from pathlib import Path
import sys,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E493_preregistration.json');f=load('data/metadata/E493_output_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);count=0
for c in load('results/E493/v1/toy_cases.json'):
 inp=c['input'];units=sorted(set(u for row in inp['encoded'] for u in row));expected=set()
 for values in itertools.permutations(['a','b','aa','ab','ba','bb'],len(units)):
  count+=1;k=dict(zip(units,values))
  if all(''.join(k[u] for u in row) in inp['vocabulary'] for row in inp['encoded']):expected.add(tuple(sorted(k.items())))
 actual={tuple(map(tuple,k)) for k in c['result']['solutions']};assert actual<=expected
 if c['result']['status']=='COMPLETE':assert actual==expected
 if c['arm'].endswith('_cap'):assert c['result']['status']=='CENSORED' and not c['result']['model_unique_key']
stress=load('results/E493/v1/stress.json');r=stress['iterative_result'];assert stress['rows']==p['stress_rows']>p['recursion_limit'] and r['status']=='COMPLETE' and r['solutions']==[[[0,'ab']]] and r['word_checks']==p['stress_rows']
# A single unit repeated in separate words must equal the sole dictionary word.
assert r['nodes']==p['stress_rows']+4
known=load('results/E493/v1/known_regression.json');assert len(known)==12 and all(c['exact_conformance'] for c in known)
dump(Path('results/E493/v1/independent_finite_and_depth_audit.json'),dict(status='pass',finite_codebooks_checked=count,stress_unique_key_mathematically_checked=True,stress_nodes_checked=r['nodes'],known_conformance_is_shared_engine_not_independent=True,recursion_limit_unchanged=True))
