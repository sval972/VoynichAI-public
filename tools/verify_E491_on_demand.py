from pathlib import Path
import sys,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E491_preregistration.json');f=load('data/metadata/E491_output_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);checked=0;keycount=0
for c in load('results/E491/v1/cases.json'):
 inp=c['input'];units=sorted(set(u for row in inp['encoded'] for u in row));expected=set()
 for values in itertools.permutations(['a','b','aa','ab','ba','bb'],len(units)):
  checked+=1;k=dict(zip(units,values))
  if all(''.join(k[u] for u in row) in inp['vocabulary'] for row in inp['encoded']):expected.add(tuple(sorted(k.items())))
 actual={tuple(map(tuple,k)) for k in c['result']['solutions']};assert actual<=expected;keycount+=len(actual)
 if c['result']['status']=='COMPLETE':assert actual==expected
 if c['arm'].endswith('_cap'):assert c['result']['status']=='CENSORED' and not c['result']['model_unique_key']
dump(Path('results/E491/v1/independent_keyset_audit.json'),dict(status='pass',full_codebooks_checked=checked,returned_keys_checked=keycount,complete_keysets_equal=True,caps_conservative=True,no_recursive_solver_called=True))
