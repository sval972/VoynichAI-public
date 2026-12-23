from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E664_independent_trace import verify_extension
from tools.E665_independent_omission_trace import verify_omission_trace
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','input_freeze','transfer_freeze']:verify_bindings(load('data/metadata/E666_'+n+'.json')['bindings'])
check_guard('E666_MISSING_COUNT_VS_MEMBERSHIP_TRANSFER')
out=Path('results/E666/v1/TRANSFER');s=load(out/'summary.json');assert s['status']=='COMPLETE_EXECUTION' and s['new_cases']==12
teachers={c['control_id']:dict(c['codebook']['bindings']) for c in load('results/E662/v1/CONTROLS/TRUTH_ONLY/teacher_codebooks.json')};details=[];counts=collections.Counter();start=time.monotonic()
for path,c in zip(s['case_paths'],load('results/E666/v1/INPUT/cases_without_paired_labels.json'),strict=True):
    d,=read(path);r=d['result'];assert d['case']==c and d['original_learning_word_types']==c['learning_word_types'] and d['lexical_constraint_word_ids']==c['lexical_constraint_word_ids'] and d['lexically_unconstrained_word_ids']==c['lexically_unconstrained_word_ids'] and d['paired_meanings_and_teacher_maps_not_read']
    learning=read(c['learning_path']);selected=[learning[i]['units'] for i in c['lexical_constraint_word_ids']];dictionary=load(c['dictionary_path']);lex=set(dictionary);theta=teachers[c['control_id']];actual_misses=sum(''.join(theta[u] for u in x['units']) not in lex for x in learning)
    assert all(theta[u]==v for u,v in c['seed_bindings'])
    if c['arm']=='COUNT_ONLY':
        assert c['lexical_constraint_word_ids']==list(range(len(learning))) and not c['lexically_unconstrained_word_ids'] and c['omission_budget']==actual_misses
        verify_omission_trace(selected,dictionary,c['unit_inventory'],c['alphabet'],c['max_expansion'],c['seed_bindings'],c['omission_budget'],r)
    else:
        verify_extension(selected,dictionary,c['unit_inventory'],c['alphabet'],c['max_expansion'],c['seed_bindings'],r)
        assert all(''.join(theta[u] for u in w) in lex for w in selected) and set(c['lexical_constraint_word_ids'])|set(c['lexically_unconstrained_word_ids'])==set(range(len(learning))) and not set(c['lexical_constraint_word_ids'])&set(c['lexically_unconstrained_word_ids'])
    assert r['status']!='MODEL_EXCLUDED' and all(theta[u]==v for u,v in r['final_bindings'])
    details.append(dict(case_id=c['case_id'],base_case_id=c['base_case_id'],control_id=c['control_id'],seed_clues=c['seed_clues'],arm=c['arm'],status=r['status'],seed_units=len(c['seed_bindings']),final_units=len(r['final_bindings']),gained_units=len(r['final_bindings'])-len(c['seed_bindings']),oracle_actual_missing_types=actual_misses,original_word_types=len(learning),lexically_unconstrained_types=len(c['lexically_unconstrained_word_ids']),wrong_committed_values=0,checks=r['candidate_membership_checks'],rounds=len(r['rounds'])))
    counts[r['status']]+=1
    if time.monotonic()-start>600:raise TimeoutError('Independent transfer audit phase cap')
assert counts==s['counts']
dump(out/'independent_transfer_audit.json',dict(all_complete=True,status='pass_count_and_mask_trace_certificates_and_all_word_memberships',cases=12,counts=dict(counts),case_details=details,P1_teacher_consistency='PASS',P4_oracle_information='PASS',no_propagator_import=True,teacher_values_first_read_after_transfer_freeze=True,seconds=time.monotonic()-start));print(dict(cases=12,counts=dict(counts)))

