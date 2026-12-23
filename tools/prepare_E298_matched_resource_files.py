"""Prepare a separate matched resource worker/auditor, without numerical execution."""
from pathlib import Path
import ast
p=Path('tools/run_E296_reverse_open_scaling.py').read_text(encoding='utf-8')
p=p.replace("Path('results/E296/v1')","Path('results/E298/v1')").replace('data/metadata/E296_preregistration.json','data/metadata/E298_preregistration.json')
p=p.replace('from src.statistics.reverse_open_spelling_evidence import ReverseOpenSpellingEvidence,ReverseEvidenceResourceLimit','from src.statistics.reverse_open_spelling_evidence import ReverseEvidenceResourceLimit\nfrom src.statistics.shared_growth_reverse_evidence import SharedGrowthReverseEvidence as ReverseOpenSpellingEvidence')
p=p.replace('load,dump,sha,savegz','load,dump,sha,savegz,readgz')
needle='elapsed=time.perf_counter()-T;mem=memory()'
addition="""old=readgz('results/E296/v1/case_records.jsonl.gz');pairs=[]
for before,after in zip(old,records):
 assert all(before[k]==after[k] for k in ('index','alphabet_size','bound','inventory','observation','moments','specification'))
 common=before['status']==after['status']=='COMPLETE'
 if common:
  keys=('evidence','length_posterior','action_states','complete','supported','no_word_mode','observation_derived_maximum_length','supplied_source_and_literal_identities')
  if after['moments']:keys+=('context_counts','chosen_rules','chosen_background','chosen_literals')
  assert all(before['analysis'][k]==after['analysis'][k] for k in keys)
  assert after['analysis']['growth_states']<=before['analysis']['growth_states']
 pairs.append(dict(index=after['index'],old_status=before['status'],new_status=after['status'],common_complete=common,old_seconds=before['seconds'],new_seconds=after['seconds'],old_growth=before['analysis']['growth_states'] if before['status']=='COMPLETE' else None,new_growth=after['analysis']['growth_states'] if after['status']=='COMPLETE' else None))
savegz(O/'matched_pairs.jsonl.gz',pairs)
rescued=sum(r['old_status']=='RESOURCE_LIMIT' and r['new_status']=='COMPLETE' for r in pairs);lost=sum(r['old_status']=='COMPLETE' and r['new_status']!='COMPLETE' for r in pairs)
strict=sum(r['common_complete'] and r['new_growth']<r['old_growth'] for r in pairs)
"""
assert p.count(needle)==1;p=p.replace(needle,addition+needle)
p=p.replace('large_alphabet_bound8_all_complete=completed(large),','rescues_at_least6_resource_limits_with_no_lost_completions=rescued>=6 and lost==0,common_scientific_outputs_identical_with_strict_growth_reduction=strict>0,')
p=p.replace('predictions=pred,joint_resource_pass=', 'rescued_cases=rescued,lost_complete_cases=lost,strict_common_growth_reductions=strict,predictions=pred,joint_resource_pass=')
a=Path('tools/verify_E296_reverse_open_scaling.py').read_text(encoding='utf-8').replace("Path('results/E296/v1')","Path('results/E298/v1')").replace('data/metadata/E296_preregistration.json','data/metadata/E298_preregistration.json').replace('data/metadata/E296_audit_registration.json','data/metadata/E298_audit_registration.json')
needle="s=load(O/'summary.json');pred="
addition="""old=readgz('results/E296/v1/case_records.jsonl.gz');pairs=readgz(O/'matched_pairs.jsonl.gz');assert len(old)==len(pairs)==36
for before,after,r in zip(old,records,pairs):
 assert all(before[k]==after[k] for k in ('index','alphabet_size','bound','inventory','observation','moments','specification'))
 common=before['status']==after['status']=='COMPLETE'
 assert r==dict(index=after['index'],old_status=before['status'],new_status=after['status'],common_complete=common,old_seconds=before['seconds'],new_seconds=after['seconds'],old_growth=before['analysis']['growth_states'] if before['status']=='COMPLETE' else None,new_growth=after['analysis']['growth_states'] if after['status']=='COMPLETE' else None)
 if common:
  keys=('evidence','length_posterior','action_states','complete','supported','no_word_mode','observation_derived_maximum_length','supplied_source_and_literal_identities')
  if after['moments']:keys+=('context_counts','chosen_rules','chosen_background','chosen_literals')
  assert all(before['analysis'][k]==after['analysis'][k] for k in keys) and r['new_growth']<=r['old_growth']
rescued=sum(r['old_status']=='RESOURCE_LIMIT' and r['new_status']=='COMPLETE' for r in pairs);lost=sum(r['old_status']=='COMPLETE' and r['new_status']!='COMPLETE' for r in pairs);strict=sum(r['common_complete'] and r['new_growth']<r['old_growth'] for r in pairs)
"""
assert a.count(needle)==1;a=a.replace(needle,addition+needle)
a=a.replace('large_alphabet_bound8_all_complete=completed(large),','rescues_at_least6_resource_limits_with_no_lost_completions=rescued>=6 and lost==0,common_scientific_outputs_identical_with_strict_growth_reduction=strict>0,')
a=a.replace("assert s['predictions']==pred", "assert s['rescued_cases']==rescued and s['lost_complete_cases']==lost and s['strict_common_growth_reductions']==strict\nassert s['predictions']==pred")
a=a.replace('qualified_kernel_hash_preserved=True,','rescued_cases=rescued,lost_complete_cases=lost,strict_common_growth_reductions=strict,common_complete_cases=sum(r[\'common_complete\'] for r in pairs),qualified_kernel_hash_preserved=True,')
for name,code in [('tools/run_E298_matched_resource.py',p),('tools/verify_E298_matched_resource.py',a)]:
 ast.parse(code);target=Path(name);assert not target.exists();target.write_text(code,encoding='utf-8')
print(dict(status='matched worker/auditor prepared; no execution'))
