from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
failed='logs/storage_resume_2026_10_03/OP_E981_qualification_v2_guard.json';assert read(failed)['worker_returncode']==1
assert not(R/'data/metadata/E981_code_freeze.json').exists()and not(R/'results/E981/v1/raw').exists()and not(R/'results/E981/v1/qualification_v2.json').exists()
assert list((R/'results/E981/v1/qualification/core_v2').iterdir())==[]
folder=R/'results/E981/prequalification_v3';folder.mkdir(parents=True,exist_ok=False);manifest='data/metadata/E981_stage_manifest.json';oldsha=sha(manifest);(folder/'prior_stage_manifest.json').open('xb').write((R/manifest).read_bytes());changes=[]
p=R/'tools/E981_zip_cases.txt';b=p.read_bytes();(folder/(p.name+'.prior')).open('xb').write(b);s=b.decode();assert ';good=A('in s;s=s.replace(';good=A(',';baseline_projection=A(').replace('p.pop(key);good.pop(key)','p.pop(key);baseline_projection.pop(key)').replace('assert p==good','assert p==baseline_projection');p.write_bytes(s.encode())
s=(R/'tools/qualify_E981_v2.py').read_bytes().decode().replace(';good=A(',';baseline_projection=A(').replace('p.pop(key);good.pop(key)','p.pop(key);baseline_projection.pop(key)').replace('assert p==good','assert p==baseline_projection').replace("Q+'/core_v2'","Q+'/core_v3'").replace("io.BASE+'/qualification_v2.json'","io.BASE+'/qualification_v3.json'");ast.parse(s);(R/'tools/qualify_E981_v3.py').open('xb').write(s.encode())
for name in ['qualify_E981_outer.py','freeze_E981.py','close_E981.py']:
 p=R/'tools'/name;b=p.read_bytes();old=sha(p);(folder/(name+'.prior-unrun')).open('xb').write(b);s=b.decode()
 if name=='qualify_E981_outer.py':s=s.replace("Q+'/core_v2/positive/packet.json'","Q+'/core_v3/positive/packet.json'")
 if name=='freeze_E981.py':
  s=s.replace("io.BASE+'/qualification_v2.json'","io.BASE+'/qualification_v3.json'")
  start=s.index("tags=['OP_E981_");end=s.index('\n',start);s=s[:start]+"tag_versions={'registration':1,'code_preparation':2,'stage_preparation':3,'qualification':3,'outer_qualification':1}\ntags=['OP_E981_'+key+'_v'+str(version)for key,version in tag_versions.items()]"+s[end:]
  s=s.replace("paths={'logs/","paths={'logs/storage_resume_2026_10_03/OP_E981_qualification_v2.log','logs/storage_resume_2026_10_03/OP_E981_qualification_v2_guard.json','logs/storage_resume_2026_10_03/OP_E981_stage_preparation_v2.log','logs/storage_resume_2026_10_03/OP_E981_stage_preparation_v2_guard.json','logs/",1)
 if name=='close_E981.py':
  needle="tag='OP_E981_'+suffix+('_v2'if suffix in ['code_preparation','stage_preparation','qualification']else'_v1')";assert needle in s;s=s.replace(needle,"tag='OP_E981_'+suffix+'_v'+str({'code_preparation':2,'stage_preparation':3,'qualification':3}.get(suffix,1))")
  s=s.replace("extra=['logs/","extra=['logs/storage_resume_2026_10_03/OP_E981_qualification_v2.log','logs/storage_resume_2026_10_03/OP_E981_qualification_v2_guard.json','logs/storage_resume_2026_10_03/OP_E981_stage_preparation_v2.log','logs/storage_resume_2026_10_03/OP_E981_stage_preparation_v2_guard.json','logs/",1)
 ast.parse(s);p.write_bytes(s.encode());changes.append(dict(path='tools/'+name,old_SHA256=old,new_SHA256=sha(p)))
m=read(manifest)
for entry in m['stages']:
 if entry['phase']=='qualification':entry.update(script='tools/qualify_E981_v3.py',guard_tag='OP_E981_qualification_v3',version=3)
 entry['script_sha256']=sha(entry['script'])
for phase in [r['phase']for r in m['stages']]:assert A(m,phase,R,False)==B(m,phase,R,False)
(R/manifest).write_bytes((json.dumps(m,indent=2)+'\n').encode())
write('data/metadata/E981_stage_preparation_v3.json',dict(utc=now(),manifest_SHA256=sha(manifest),prior_manifest_SHA256=oldsha,prior_manifest_archive=(folder/'prior_stage_manifest.json').relative_to(R).as_posix(),both_planners_agree=True,before_actual_freeze_or_source=True))
write('data/metadata/E981_prequalification_revision_v3.json',dict(utc=now(),changes=changes,failed_owned_guard=failed,failed_owned_guard_SHA256=sha(failed),cause='Owned payload-corruption comparison reused header-fixture variable good; give comparison its own name.',new_qualification='tools/qualify_E981_v3.py',new_output='results/E981/v1/qualification_v3.json',original_outputs_ABSENT=True,prior_core_v2_EMPTY=True,conditional_original_missing_paths=['results/E981/v1/qualification.json','results/E981/v1/qualification_v2.json','results/E981/v1/qualification/core/positive','results/E981/v1/qualification/core_v2/positive'],before_actual_freeze_source_or_reading=True,scientific_criteria_and_expected_verdicts_unchanged=True))
print('E981 owned test namespace collision corrected in freshv3 qualification; original failures and missing outputs preserved.')
