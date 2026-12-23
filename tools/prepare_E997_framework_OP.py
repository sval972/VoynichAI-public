from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E997_preregistration.json')['bindings'].items():assert sha(p)==h,p
files=['E996_io.py','E996_runtime.py','E996_ledger_io.py','E996_driver.py','E996_actual_driver_entry.py','final_E996.py','E996_order.py','E996_release_batch.py','issue_E996_launch_permit.py','build_E996_OP.py','prepare_E996_owned_presentation_OP.py','prepare_E996_reading.py','record_E996_reading.py','prepare_E996_stage_manifest_OP.py']
for name in files:
 target='tools/'+name.replace('E996','E997');s=(R/'tools'/name).read_text().replace('E996','E997')
 if name=='E996_driver.py':
  s=s.replace('stem,240)','stem,300)').replace("else:assert values[0]['status']=='CONTRACT_REFUSAL'","else:\n   assert values[0]['status']in ['CONTRACT_REFUSAL','CENSORED']\n   if values[0]['status']=='CENSORED':P1='FORMAL_LANGUAGE_ANALYSIS_CENSORED'")
  start=s.index(",('no_native_word_or_operator_human_output_no_protected_input',True)");end=s.index(']);io.write(dest,result)',start)
  s=s[:start]+",('no_native_input_or_new_key_search',True),('reused_constructed_control_only',True),('shared_direct_DP_and_serialization_not_independent_source',True)"+s[end:]
 if name=='final_E996.py':s=s.replace('else 600','else 720')
 if name=='prepare_E996_reading.py':s=s.replace('only_aggregate_last_eligible_shape_metadata=True','only_aggregate_fixed_pair_formal_language_metadata=True')
 ast.parse(s);(R/target).open('xb').write(s.encode())
write('data/metadata/E997_framework_preparation.json',dict(utc=now(),new_scope_framework_only=True,no_actual_control_or_native_input_decoded=True,driver_actor300_outer720=True,formal_censor_distinct_from_contract_refusal=True,source_bindings={('tools/'+p):sha('tools/'+p)for p in files},new_bindings={('tools/'+p.replace('E996','E997')):sha('tools/'+p.replace('E996','E997'))for p in files}))
print('E997 namespaced framework prepared; formal censor distinct, no native-analysis flags or new source read.')
