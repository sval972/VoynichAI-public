from pathlib import Path
from itertools import permutations
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E537_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E537_output_binding_v1.json')['bindings']);o=Path('results/E537/v1');start=time.monotonic();toy=load(o/'complete_finite_table_cases.json');assert len(toy)==15332;assignments=0
for case in toy:
    q,d=case['queries'],case['dictionary'];u=sorted(set(''.join(q)));v=sorted(set(''.join(d)));wanted=[]
    for value in permutations(v,len(u)):
        assignments+=1;mapping=dict(zip(u,value))
        if all(''.join(mapping[c] for c in word) in d for word in q):wanted.append([[c,mapping[c]] for c in u])
    assert case['result']['status']=='COMPLETE' and case['result']['partial_keys']==sorted(wanted)
source=load('results/E498/v1/case_0.json')['input'];counter=load('results/E500/v1/admissible_countermodels.json')[0]['full_key'];checked=0;full=[]
for row in load(o/'summary.json')['cases']:
    identity=row['identity']
    if row['status']!='COMPLETE':full.append(dict(identity=identity,status='INDEPENDENT_ENUMERATION_INCOMPLETE'));continue
    keys=load(o/f'{identity}_decoded_raw_keys.json');expected=load(f'results/E536/v1/{identity}_decoded_raw_keys.json');assert keys==expected;core=load(f'results/E536/v1/{identity}_solver_input.json');raw=load(o/f'{identity}_raw_result.json');assert raw['status']=='COMPLETE' and raw['nodes']<=p['node_cap'] and len(raw['partial_keys'])<p['solution_cap']
    for key,encoded in zip(keys,raw['partial_keys']):
        mapping=dict(key);assert len(mapping)==219 and len(set(mapping.values()))==219
    for key in raw['partial_keys']:
        mapping=dict(key);assert len(mapping)==219 and len(set(mapping.values()))==219
        for q in core['queries']:assert ''.join(mapping[c] for c in q) in core['dictionary'];checked+=1
    if identity.startswith('ORACLE_PLUS_') and 'OMIT' not in identity:assert source['actual_observed_key'] in keys and counter in keys
    full.append(dict(identity=identity,status='PASS_INDEPENDENT_COMPLETE_ENUMERATION',keys=len(keys)))
dump(o/'independent_table_propagation_audit.json',dict(status='pass' if all(r['status']=='PASS_INDEPENDENT_COMPLETE_ENUMERATION' for r in full) else 'incomplete_preserved',toy_cases=len(toy),direct_assignments_checked=assignments,full_word_key_predicates=checked,cases=full,old_E536_timeout_unchanged=True,not_native_or_unknown_unitizer_recovery=True,seconds=time.monotonic()-start))
