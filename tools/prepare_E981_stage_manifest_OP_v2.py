from pathlib import Path
import sys,ast,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
failed='logs/storage_resume_2026_10_03/OP_E981_qualification_v1_guard.json';assert read(failed)['worker_returncode']==1
assert not(R/'data/metadata/E981_code_freeze.json').exists()and not(R/'results/E981/v1/raw').exists()and not(R/'results/E981/v1/qualification.json').exists()
assert list((R/'results/E981/v1/qualification/core').iterdir())==[]
folder=R/'results/E981/prequalification_v2';folder.mkdir(parents=True,exist_ok=False);oldmanifest='data/metadata/E981_stage_manifest.json';oldsha=sha(oldmanifest);(folder/'original_stage_manifest.json').open('xb').write((R/oldmanifest).read_bytes());changes=[]
for name in ['E981_qualification_helpers.py','qualify_E981_outer.py','freeze_E981.py','close_E981.py']:
 p=R/'tools'/name;b=p.read_bytes();old=sha(p);(folder/(name+'.prior-edition')).open('xb').write(b);s=b.decode()
 if name=='E981_qualification_helpers.py':
  assert 'zipfile,io,struct'in s and s.count('io.BytesIO()')==1;s=s.replace('zipfile,io,struct','zipfile,io as memory_io,struct').replace('io.BytesIO()','memory_io.BytesIO()')
 if name=='qualify_E981_outer.py':s=s.replace("Q+'/core/positive/packet.json'","Q+'/core_v2/positive/packet.json'")
 if name=='freeze_E981.py':
  s=s.replace("io.BASE+'/qualification.json'","io.BASE+'/qualification_v2.json'")
  s=s.replace("('_v2'if s=='code_preparation'else'_v1')","('_v2'if s in ['code_preparation','stage_preparation','qualification']else'_v1')")
  needle="paths=set(r['bindings'])";assert needle in s;s=s.replace(needle,"paths={'logs/storage_resume_2026_10_03/OP_E981_qualification_v1.log','logs/storage_resume_2026_10_03/OP_E981_qualification_v1_guard.json','logs/storage_resume_2026_10_03/OP_E981_stage_preparation_v1.log','logs/storage_resume_2026_10_03/OP_E981_stage_preparation_v1_guard.json'}|set(r['bindings'])")
 if name=='close_E981.py':
  s=s.replace("('_v2'if suffix=='code_preparation'else'_v1')","('_v2'if suffix in ['code_preparation','stage_preparation','qualification']else'_v1')")
  s=s.replace('extra=[]',"extra=['logs/storage_resume_2026_10_03/OP_E981_qualification_v1.log','logs/storage_resume_2026_10_03/OP_E981_qualification_v1_guard.json','logs/storage_resume_2026_10_03/OP_E981_stage_preparation_v1.log','logs/storage_resume_2026_10_03/OP_E981_stage_preparation_v1_guard.json']")
 ast.parse(s);p.write_bytes(s.encode());changes.append(dict(path='tools/'+name,old_SHA256=old,new_SHA256=sha(p)))
source='tools/qualify_E981.py';s=(R/source).read_bytes().decode();s=s.replace("Q+'/core'","Q+'/core_v2'").replace("io.BASE+'/qualification.json'","io.BASE+'/qualification_v2.json'");ast.parse(s);(R/'tools/qualify_E981_v2.py').open('xb').write(s.encode())
m=read(oldmanifest)
for entry in m['stages']:
 if entry['phase']=='qualification':entry.update(script='tools/qualify_E981_v2.py',guard_tag='OP_E981_qualification_v2',version=2)
 entry['script_sha256']=sha(entry['script'])
for phase in [row['phase']for row in m['stages']]:assert A(m,phase,R,False)==B(m,phase,R,False)
(R/oldmanifest).write_bytes((__import__('json').dumps(m,indent=2,ensure_ascii=True)+'\n').encode())
write('data/metadata/E981_stage_preparation_v2.json',dict(utc=now(),manifest_SHA256=sha(oldmanifest),prior_manifest_SHA256=oldsha,prior_manifest_exact_archive=(folder/'original_stage_manifest.json').relative_to(R).as_posix(),both_independent_planners_agree=True,failed_owned_qualification_preserved=True,source_or_actual_pipeline_not_started=True))
write('data/metadata/E981_prequalification_revision_v2.json',dict(utc=now(),changes=changes,failed_owned_guard=failed,failed_owned_guard_SHA256=sha(failed),cause='Project io alias shadowed stdlib io in owned ZIP fixture writer; use memory_io.',new_qualification='tools/qualify_E981_v2.py',new_output='results/E981/v1/qualification_v2.json',old_qualification_output_ABSENT=True,old_core_directory_EMPTY=True,conditional_original_missing_paths=['results/E981/v1/qualification.json','results/E981/v1/qualification/core/positive'],before_actual_freeze_source_or_reading=True,scientific_criteria_and_expected_fixture_verdicts_unchanged=True))
print('E981 owned-fixture import collision corrected in unfrozen edition; original qualification/manifest preserved, freshv2output.')
