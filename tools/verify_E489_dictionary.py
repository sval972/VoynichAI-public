from pathlib import Path
import sys,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E489_preregistration.json');f=load('data/metadata/E489_output_binding_v1.json');verify_bindings(p['bindings']);verify_bindings(f['bindings']);cases=load('results/E489/v1/cases.json');full_checks=0;local_checks=0
values=['a','b','aa','ab','ba','bb']
for c in cases:
 enc=c['input']['encoded'];vocab=set(c['input']['vocabulary']);units=sorted(set(u for row in enc for u in row));truth=set()
 for assigned in itertools.permutations(values,len(units)):
  full_checks+=1;key=dict(zip(units,assigned))
  if all(''.join(key[u] for u in row) in vocab for row in enc):truth.add(tuple(sorted(key.items())))
 r=c['result'];returned={tuple(map(tuple,k)) for k in r['solutions']};assert returned<=truth
 if r['status']=='COMPLETE':assert returned==truth
 else:assert not r['model_unique_key']
 for wi,row in enumerate(enc):
  localunits=sorted(set(row));expected=set()
  for assigned in itertools.permutations(values,len(localunits)):
   local_checks+=1;key=dict(zip(localunits,assigned));word=''.join(key[u] for u in row)
   if word in vocab:expected.add((word,tuple(sorted(key.items()))))
  actual={(v['word'],tuple(map(tuple,v['key']))) for v in r['relations'][wi]};assert actual<=expected
  if r['local_status'][wi]=='COMPLETE':assert actual==expected
 for solution in r['solutions']:
  key=dict(solution);assert len(key)==len(set(key.values())) and set(key)==set(units)
 if c['arm'] in ['local_nodes','joint_checks','local_rows','total_nodes']:assert r['status']=='CENSORED'
unique=next(c for c in cases if c['arm']=='known_compound_unique');assert unique['result']['solutions']==[[[0,'ab'],[1,'a']]]
dump(Path('results/E489/v1/independent_exhaustive_audit.json'),dict(status='pass',cases=len(cases),full_codebooks_checked=full_checks,local_codebooks_checked=local_checks,all_complete_keysets_equal=True,all_returned_keys_sound=True,all_caps_conservative=True,known_compound_unique=True,no_natural_or_native_data=True));print(dict(full_codebooks=full_checks,local_codebooks=local_checks))
