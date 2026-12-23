from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
assert not(R/'data/metadata/E988_code_freeze.json').exists()and not(R/'data/raw/comparisons/lindemann_bowern/E988').exists()
folder=R/'results/E988/v1/prebuild_v2';folder.mkdir(exist_ok=False);old={}
for name in ['tools/E988_runtime.py','tools/freeze_E988.py','tools/close_E988.py','data/metadata/E988_stage_manifest.json','data/metadata/E988_stage_preparation.json']:
 target=folder/Path(name).name;target.open('xb').write((R/name).read_bytes());old[name]=dict(sha256=sha(name),archive=target.relative_to(R).as_posix())
p=R/'tools/E988_runtime.py';s=p.read_text(encoding='utf8').replace('module.__name__in sys.builtin_module_names','module.__name__ in sys.builtin_module_names');ast.parse(s);p.write_text(s,encoding='utf8',newline='\n')
(R/'tools/build_E988_OP_v2.py').open('xb').write((R/'tools/build_E988_OP.py').read_bytes())
p=R/'tools/freeze_E988.py';s=p.read_text(encoding='utf8').replace("tags=['OP_E988_'+s+'_v1'for s in", "tags=['OP_E988_'+s+('_v2'if s in ['build','stage_preparation']else '_v1')for s in")
s=s.replace("for tag in tags:\n paths.update", "for tag in tags+['OP_E988_build_v1','OP_E988_stage_preparation_v1']:\n paths.update")
ast.parse(s);p.write_text(s,encoding='utf8',newline='\n')
p=R/'tools/close_E988.py';s=p.read_text(encoding='utf8').replace("tag='OP_E988_'+suffix+'_v1';io.guard(tag)","tag='OP_E988_'+suffix+('_v2'if suffix in ['build','stage_preparation']else '_v1');io.guard(tag)")
s=s.replace("owned=set()", "extra += ['logs/storage_resume_2026_10_03/'+tag+x for tag in ['OP_E988_build_v1','OP_E988_stage_preparation_v1']for x in ['.log','_guard.json']]\nextra += [p.relative_to(R).as_posix()for p in (R/'logs/stage_dispatch/OP_E988_build_v1').iterdir()if p.is_file()]\nowned=set()")
ast.parse(s);p.write_text(s,encoding='utf8',newline='\n')
for p in(R/'tools').glob('*E988*.py'):ast.parse(p.read_text(encoding='utf8'))
m=read('data/metadata/E988_stage_manifest.json')
for row in m['stages']:
 if row['phase']=='build':row.update(script='tools/build_E988_OP_v2.py',guard_tag='OP_E988_build_v2',version=2)
 row['script_sha256']=sha(row['script'])
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
for row in m['stages']:assert A(m,row['phase'],R,False)==B(m,row['phase'],R,False)
(R/'data/metadata/E988_stage_manifest.json').write_text(json.dumps(m,indent=2)+'\n',encoding='utf8')
write('data/metadata/E988_prebuild_revision.json',dict(utc=now(),original_bindings=old,cause='Missing space in module.__name__ in runtime metadata expression caused initial build import SyntaxError',original_build_check_json_ABSENT=True,original_build_v1_guard_failed_and_preserved=True,qualification_and_actual_source_not_started=True,math_algorithms_or_previous_qualified_oracle_not_changed=True,original_P0_partial=False))
(R/'data/metadata/E988_stage_preparation.json').write_text(json.dumps(dict(utc=now(),version=2,manifest_SHA256=sha('data/metadata/E988_stage_manifest.json'),nine_checked_stages=True,both_planners_agree=True,original_manifest_and_failed_build_preserved=True,no_actual_source_computation=True),indent=2)+'\n',encoding='utf8')
print('E988 failed prequalification runtime-syntax build preserved; corrected edition and separate v2 build prepared before source/freeze.')
