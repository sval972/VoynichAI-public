from pathlib import Path
import sys,json,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
g=read('logs/storage_resume_2026_10_03/OP_E995_freeze_v1_guard.json');assert g['worker_returncode']!=0 and not g['stop_reason']and not g['storage_events']
for path in ['data/metadata/E995_code_freeze.json','results/E995/v1/run','results/E995/v1/independent_audit.json']:assert not(R/path).exists()
folder=R/'results/E995/v1/prebuild/freeze_v2_amendment';folder.mkdir(exist_ok=False)
for path in ['tools/freeze_E995.py','tools/close_E995.py','data/metadata/E995_stage_manifest.json']:(folder/Path(path).name).open('xb').write((R/path).read_bytes())
s=(R/'tools/freeze_E995.py').read_text().replace("r['tracked_frozen_release_cap']","r['scope_storage_cap']-16*2**20").replace("completed_freeze_guard_tag='OP_E995_freeze_v1'","completed_freeze_guard_tag='OP_E995_freeze_v2'")
assert s!=(R/'tools/freeze_E995.py').read_text();s=s.replace("for tag in tags:io.guard(tag)","for tag in tags:io.guard(tag)\nfailed=io.read('logs/storage_resume_2026_10_03/OP_E995_freeze_v1_guard.json');assert failed['worker_returncode']!=0 and not failed['stop_reason']and not failed['storage_events']\nassert not io.local(io.FREEZE).exists()")
s=s.replace("classification=classify(paths,R);","paths.update('logs/storage_resume_2026_10_03/OP_E995_freeze_v1'+v for v in ['.log','_guard.json']);paths.update(p.relative_to(R).as_posix()for p in (R/'logs/stage_dispatch/OP_E995_freeze_v1').iterdir()if p.is_file())\nclassification=classify(paths,R);")
ast.parse(s);(R/'tools/freeze_E995_v2.py').open('xb').write(s.encode())
c=(R/'tools/close_E995.py').read_text().replace(" tag='OP_E995_'+suffix+'_v1';io.guard(tag)"," tag='OP_E995_'+suffix+('_v2'if suffix=='freeze'else'_v1');io.guard(tag)");assert c!=(R/'tools/close_E995.py').read_text();ast.parse(c);(R/'tools/close_E995.py').write_bytes(c.encode())
m=read('data/metadata/E995_stage_manifest.json')
for row in m['stages']:
 if row['phase']=='freeze':row.update(script='tools/freeze_E995_v2.py',script_sha256=sha('tools/freeze_E995_v2.py'),guard_tag='OP_E995_freeze_v2',version=2)
 if row['phase']=='closure':row['script_sha256']=sha('tools/close_E995.py')
(R/'data/metadata/E995_stage_manifest.json').write_bytes((json.dumps(m,ensure_ascii=True,indent=2)+'\n').encode())
write('data/metadata/E995_freeze_v2_amendment.json',dict(utc=now(),status='PROSPECTIVE_TECHNICAL_RELEASE_CORRECTION',failure='Original freeze used an absent copied tracked_frozen_release_cap field; registered scope_storage_cap unchanged',original_failed_guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_E995_freeze_v1_guard.json'),original_code_freeze_ABSENT=True,original_final_config_EXISTS=True,actual_native_or_resource_cache_decodes=0,scientific_code_inputs_caps_predictions_and_qualification_unchanged=True,first_actual_source_run_still_not_started=True,original_failed_freeze_script_and_manifest_preserved=True,new_freeze_script_SHA256=sha('tools/freeze_E995_v2.py'),current_manifest_SHA256=sha('data/metadata/E995_stage_manifest.json'),not_original_failed_guard_replay=True))
print('E995 original release bookkeeping failure retained; separate prospective freeze v2 uses unchanged registered cap, no actual input read.')
