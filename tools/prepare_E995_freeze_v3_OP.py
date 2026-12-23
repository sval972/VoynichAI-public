from pathlib import Path
import sys,json,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for n in [1,2]:
 g=read(f'logs/storage_resume_2026_10_03/OP_E995_freeze_v{n}_guard.json');assert g['worker_returncode']!=0 and not g['stop_reason']and not g['storage_events']
for path in ['data/metadata/E995_code_freeze.json','results/E995/v1/run','results/E995/v1/independent_audit.json']:assert not(R/path).exists()
folder=R/'results/E995/v1/prebuild/freeze_v3_amendment';folder.mkdir(exist_ok=False)
for path in ['tools/close_E995.py','data/metadata/E995_stage_manifest.json']:(folder/Path(path).name).open('xb').write((R/path).read_bytes())
config=dict(version='E995_IMMUTABLE_OUTER_V1',source='data/metadata/E995_source_spec.json',out='results/E995/v1/run',dest='results/E995/v1/independent_audit.json');assert read('results/E995/v1/final_config.json')==config;before=sha('results/E995/v1/final_config.json')
s=(R/'tools/freeze_E995_v2.py').read_text();old="io.write(io.BASE+'/final_config.json',dict(version='E995_IMMUTABLE_OUTER_V1',source=io.SOURCE,out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json'))";assert s.count(old)==1
s=s.replace(old,"assert io.read(io.BASE+'/final_config.json')==dict(version='E995_IMMUTABLE_OUTER_V1',source=io.SOURCE,out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json')").replace("completed_freeze_guard_tag='OP_E995_freeze_v2'","completed_freeze_guard_tag='OP_E995_freeze_v3'")
s=s.replace('classification=classify(paths,R);',"paths.update('logs/storage_resume_2026_10_03/OP_E995_freeze_v2'+v for v in ['.log','_guard.json']);paths.update(p.relative_to(R).as_posix()for p in (R/'logs/stage_dispatch/OP_E995_freeze_v2').iterdir()if p.is_file())\nclassification=classify(paths,R);")
ast.parse(s);(R/'tools/freeze_E995_v3.py').open('xb').write(s.encode())
c=(R/'tools/close_E995.py').read_text().replace("('_v2'if suffix=='freeze'else'_v1')","('_v3'if suffix=='freeze'else'_v1')");assert c!=(R/'tools/close_E995.py').read_text();ast.parse(c);(R/'tools/close_E995.py').write_bytes(c.encode())
m=read('data/metadata/E995_stage_manifest.json')
for row in m['stages']:
 if row['phase']=='freeze':row.update(script='tools/freeze_E995_v3.py',script_sha256=sha('tools/freeze_E995_v3.py'),guard_tag='OP_E995_freeze_v3',version=3)
 if row['phase']=='closure':row['script_sha256']=sha('tools/close_E995.py')
(R/'data/metadata/E995_stage_manifest.json').write_bytes((json.dumps(m,ensure_ascii=True,indent=2)+'\n').encode())
assert sha('results/E995/v1/final_config.json')==before
write('data/metadata/E995_freeze_v3_amendment.json',dict(utc=now(),failure='v2 correctly refused overwrite of final_config created by v1; oversight in first correction',existing_exact_final_config_SHA256=before,existing_config_checked_without_rewrite=True,original_code_freeze_ABSENT=True,actual_native_or_resource_cache_decodes=0,scientific_code_inputs_caps_predictions_qualification_unchanged=True,original_failed_guards_and_editions_preserved=True,new_freeze_script_SHA256=sha('tools/freeze_E995_v3.py'),current_manifest_SHA256=sha('data/metadata/E995_stage_manifest.json')))
print('E995 freeze v3 checks the exact original immutable config without overwriting; both failed release editions retained.')
