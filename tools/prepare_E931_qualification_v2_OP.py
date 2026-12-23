from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now,local
g=read('logs/storage_resume_2026_10_03/OP_E931_qualification_v1_guard.json');assert g['worker_returncode']==1 and not g['stop_reason']and not g['storage_events']
failed='tools/qualify_E931.py';s=local(failed).read_text(encoding='utf8');old="v=trial('distinct_literal_spelling',url+'/PUBLIC '+url+' '+url+'/');";new="v=trial('distinct_literal_spelling',url+'/PUBLIC '+url+' '+url+'/',selected=url+'/PUBLIC');"
assert s.count(old)==1 and "root=io.BASE+'/qualification';"in s
absent=['results/E931/v1/qualification.json','results/E931/v1/qualification','results/E931/v1/raw','results/E931/v1/tool_intent.json','results/E931/v1/independent_audit.json']
assert all(not local(p).exists()for p in absent)
v=s.replace(old,new).replace("root=io.BASE+'/qualification';","root=io.BASE+'/qualification/v2';");ast.parse(v);target='tools/qualify_E931_v2.py';local(target).open('xb').write(v.encode())
f=local('tools/freeze_E931.py').read_text(encoding='utf8');f=f.replace("'OP_E931_qualification_v1'","'OP_E931_qualification_v2'").replace("'OP_E931_freeze_v1'","'OP_E931_freeze_v2'")
marker="for tag in tags:io.guard(tag)"
addition="\nfailed=io.read('logs/storage_resume_2026_10_03/OP_E931_qualification_v1_guard.json');assert failed['worker_returncode']==1 and not failed['storage_events']and not failed['stop_reason']\nnote=io.read('data/metadata/E931_pre_source_qualification_failure.json');assert io.sha(note['failed_code_path'])==note['failed_code_SHA256']and note['criteria_unchanged']\nio.guard('OP_E931_qualification_preparation_v2')"
assert marker in f;f=f.replace(marker,marker+addition)
marker="for p in paths:\n if p.endswith('.py'):"
addition="paths.update(['logs/storage_resume_2026_10_03/OP_E931_qualification_v1.log','logs/storage_resume_2026_10_03/OP_E931_qualification_v1_guard.json','logs/storage_resume_2026_10_03/OP_E931_qualification_preparation_v2.log','logs/storage_resume_2026_10_03/OP_E931_qualification_preparation_v2_guard.json'])\n"
assert marker in f;f=f.replace(marker,addition+marker);ast.parse(f);local('tools/freeze_E931_v2.py').open('xb').write(f.encode())
write('data/metadata/E931_pre_source_qualification_failure.json',dict(utc=now(),failed_guard='logs/storage_resume_2026_10_03/OP_E931_qualification_v1_guard.json',failed_log='logs/storage_resume_2026_10_03/OP_E931_qualification_v1.log',failed_code_path=failed,failed_code_SHA256=sha(failed),cause='Owned first-literal fixture omitted selected=/PUBLIC, leaving incompatible helper default; failure before fixture directory/actualsource stages.',correction='Only pass explicit /PUBLIC first literal expected by frozen source-order rule; v2fixture subtree. Scientific predicate/capture unchanged.',new_qualification=target,new_qualification_SHA256=sha(target),original_absent_paths_observed=absent,no_actual_source_request_or_reading_or_final_rerun=True,criteria_unchanged=True,not_additional_original_P0_partial=True,old_unexecuted_freezer_preserved=True))
print('E931 first-literal fixture expectation corrected prospectively; v1code/failedguard/log preserved, no actualsource.')
