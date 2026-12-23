"""Prepare a new resource budget study, without executing a scientific case."""
from pathlib import Path
import ast
p=Path('tools/run_E298_matched_resource.py').read_text(encoding='utf-8')
p=p.replace("Path('results/E298/v1')","Path('results/E300/v1')").replace('data/metadata/E298_preregistration.json','data/metadata/E300_preregistration.json').replace('from tools.E296_control_spec import','from tools.E300_control_spec import').replace("results/E296/v1/case_records.jsonl.gz","results/E298/v1/case_records.jsonl.gz")
p=p.replace("'evidence','length_posterior','action_states','complete'","'evidence','length_posterior','action_states','growth_states','complete'")
start=p.index('pred=dict(');end=p.index("dump(O/'summary.json'",start)
block="""predicted=[]
for r in records:
 if r['alphabet_size']==48 and r['bound']==8 and not r['moments']:
  a=48;one=len(r['observation'])==1
  action=1+a+7*a*a if one else 1+2*a+22*a*a
  growth=a+7*a*a if one else a+71*a*a
  complete=r['status']=='COMPLETE'
  predicted.append(dict(index=r['index'],expected_action_states=action,expected_growth_states=growth,complete=complete,actual_action_states=r['analysis']['action_states'] if complete else None,actual_growth_states=r['analysis']['growth_states'] if complete else None))
assert len(predicted)==4
savegz(O/'state_count_predictions.jsonl.gz',predicted)
pred=dict(all36_classified_and_four_tiny_moment_cases_complete=len(records)==36 and completed(tiny),
          all32_evidence_complete_within_worker_memory_time=completed(evidence) and mem['peak_working_set_bytes']<2**30 and elapsed<=WORKER_SECONDS,
          all_four_exact_state_count_predictions_match=all(r['complete'] and r['actual_action_states']==r['expected_action_states'] and r['actual_growth_states']==r['expected_growth_states'] for r in predicted),
          common_scientific_and_counter_outputs_identical_all6_rescued=rescued==6 and lost==0)
"""
p=p[:start]+block+p[end:]
a=Path('tools/verify_E298_matched_resource.py').read_text(encoding='utf-8')
a=a.replace("Path('results/E298/v1')","Path('results/E300/v1')").replace('data/metadata/E298_preregistration.json','data/metadata/E300_preregistration.json').replace('data/metadata/E298_audit_registration.json','data/metadata/E300_audit_registration.json').replace('from tools.E296_control_spec import','from tools.E300_control_spec import').replace('results/E296/v1/case_records.jsonl.gz','results/E298/v1/case_records.jsonl.gz')
a=a.replace("'evidence','length_posterior','action_states','complete'","'evidence','length_posterior','action_states','growth_states','complete'")
start=a.index("s=load(O/'summary.json');pred=");end=a.index("assert s['rescued_cases']",start)
block="""s=load(O/'summary.json');predicted=readgz(O/'state_count_predictions.jsonl.gz')
selected=[r for r in records if r['alphabet_size']==48 and r['bound']==8 and not r['moments']]
assert len(selected)==len(predicted)==4
for r,p in zip(selected,predicted):
 size=48;one=len(r['observation'])==1;complete=r['status']=='COMPLETE'
 expected=dict(index=r['index'],expected_action_states=1+size+7*size**2 if one else 1+2*size+22*size**2,expected_growth_states=size+7*size**2 if one else size+71*size**2,complete=complete,actual_action_states=r['analysis']['action_states'] if complete else None,actual_growth_states=r['analysis']['growth_states'] if complete else None)
 assert p==expected
pred=dict(all36_classified_and_four_tiny_moment_cases_complete=completed(tiny),all32_evidence_complete_within_worker_memory_time=completed(ev) and s['memory']['peak_working_set_bytes']<2**30 and s['seconds']<=WORKER_SECONDS,all_four_exact_state_count_predictions_match=all(p['complete'] and p['actual_action_states']==p['expected_action_states'] and p['actual_growth_states']==p['expected_growth_states'] for p in predicted),common_scientific_and_counter_outputs_identical_all6_rescued=rescued==6 and lost==0)
"""
a=a[:start]+block+a[end:]
a=a.replace('qualified_kernel_hash_preserved=True,','state_count_prediction_records=4,state_count_prediction_matches=sum(p[\'complete\'] and p[\'actual_action_states\']==p[\'expected_action_states\'] and p[\'actual_growth_states\']==p[\'expected_growth_states\'] for p in predicted),qualified_kernel_hash_preserved=True,')
for name,code in [('tools/run_E300_observation_state_budget.py',p),('tools/verify_E300_observation_state_budget.py',a)]:
 ast.parse(code);target=Path(name);assert not target.exists();target.write_text(code,encoding='utf-8')
print(dict(status='separate budget worker/auditor prepared; no execution'))
