from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E665_independent_omission_trace import verify_omission_trace
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','input_freeze','transfer_freeze']:verify_bindings(load('data/metadata/E667_'+n+'.json')['bindings'])
check_guard('E667_FIXED_BUDGET_SENSITIVITY')
out=Path('results/E667/v1/TRANSFER');s=load(out/'summary.json');assert s['status']=='COMPLETE_EXECUTION' and s['records']==8
inp=load('results/E667/v1/INPUT/points_without_answers.json');base=inp['base_case'];words=[r['units'] for r in read(base['learning_path'])];dictionary=load(base['dictionary_path']);lex=set(dictionary)
theta=next(dict(c['codebook']['bindings']) for c in load('results/E662/v1/CONTROLS/TRUTH_ONLY/teacher_codebooks.json') if c['control_id']=='C1');actual=sum(''.join(theta[u] for u in w) not in lex for w in words);assert actual==2021
details=[];counts=collections.Counter();start=time.monotonic()
for path,point in zip(s['point_paths'],inp['points'],strict=True):
    c,=read(path);assert c['point']==point and c['linked_reference']==point['linked_reference']
    if point['linked_reference']:
        assert c['reference_path']==inp['linked_reference']['transfer_path'] and c['no_new_inference'];old,=read(c['reference_path']);r=old['result']
    else:
        r=c['result'];assert c['no_teacher_or_probe_meanings_loaded']
        verify_omission_trace(words,dictionary,base['unit_inventory'],base['alphabet'],base['max_expansion'],base['seed_bindings'],point['omission_budget'],r);counts[r['status']]+=1
    wrong=[[u,v] for u,v in r['final_bindings'] if theta[u]!=v];compatible=actual<=point['omission_budget']
    if compatible:assert r['status']!='MODEL_EXCLUDED' and not wrong
    details.append(dict(point_id=point['point_id'],delta=point['delta'],budget=point['omission_budget'],linked_reference=point['linked_reference'],teacher_compatible=compatible,status=r['status'],final_units=len(r['final_bindings']),wrong_committed_units=wrong,checks=r['candidate_membership_checks'],rounds=len(r['rounds'])))
    if time.monotonic()-start>600:raise TimeoutError('Sensitivity audit phase cap')
assert counts==s['new_case_counts']
dump(out/'independent_sensitivity_audit.json',dict(all_complete=True,status='pass_budget_relative_trace_certificates_and_teacher_scope',points=8,new_cases=7,linked_reference=1,actual_teacher_misses=actual,point_details=details,P1_compatible_budgets_no_false_exclusion_or_force='PASS',no_propagator_import=True,teacher_first_loaded_after_transfer_freeze=True,seconds=time.monotonic()-start));print(dict(new_counts=dict(counts)))

