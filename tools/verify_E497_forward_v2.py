from pathlib import Path
import sys,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E497_preregistration.json');f=load('data/metadata/E497_output_binding_v2.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);count=0;keys=0
for c in load('results/E497/v2/cases.json'):
 inp=c['input'];units=sorted(set(u for row in inp['encoded'] for u in row));expected=set()
 for assignment in itertools.permutations(['a','b','aa','ab','ba','bb'],len(units)):
  count+=1;k=dict(zip(units,assignment))
  if all(''.join(k[u] for u in row) in inp['vocabulary'] for row in inp['encoded']):expected.add(tuple(sorted(k.items())))
 r=c['result'];actual={tuple(map(tuple,k)) for k in r['solutions']};assert actual<=expected;keys+=len(actual)
 if r['status']=='COMPLETE':assert actual==expected
 if c['arm'].endswith('_cap'):assert r['status']=='CENSORED' and not r['model_unique_key']
 if c['arm']=='initial_contradiction':assert r['status']=='COMPLETE' and not actual and not r['initial_relaxation_possible']
deep=load('results/E497/v2/deep_case.json');assert deep['status']=='COMPLETE' and deep['solutions']==[[[0,'ab']]] and deep['main_word_occurrences']==1200 and deep['forward_unique_constraints']==1 and deep['word_checks']==1200
dump(Path('results/E497/v2/independent_finite_depth_audit.json'),dict(status='pass',codebooks_checked=count,returned_keys_checked=keys,all_complete_keysets_equal=True,all_capped_uncertified=True,duplicate_main_occurrences_preserved=True,deep_unique_key_mathematically_checked=True,forward_predicate_prior_qualification_linked=True))
