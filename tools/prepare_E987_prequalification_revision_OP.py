from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
assert not(R/'data/metadata/E987_code_freeze.json').exists()and not(R/'data/raw/comparisons/lindemann_bowern/E987').exists()
folder=R/'results/E987/v1/prequalification_v2';folder.mkdir(exist_ok=False)
names=['tools/E987_source_bindings.py','tools/freeze_E987.py','tools/close_E987.py','data/metadata/E987_stage_manifest.json','data/metadata/E987_stage_preparation.json']
original={}
for name in names:
 target=folder/Path(name).name;target.open('xb').write((R/name).read_bytes());original[name]=dict(sha256=sha(name),archive=target.relative_to(R).as_posix())
p=R/'tools/E987_source_bindings.py';s=p.read_text(encoding='utf8');s=s.replace(" validate_spec(s);root=io.local(s['private_root']);paths=[]", " if type(s)is not dict or type(s.get('private_root'))is not str:raise ValueError('mechanical source-root descriptor')\n root=io.local(s['private_root']);paths=[]\n if s['private_root']!='data/raw/comparisons/lindemann_bowern/E987'and not root.is_relative_to(io.R/(io.BASE+'/qualification')):raise ValueError('mechanical root scope')")
ast.parse(s);p.write_text(s,encoding='utf8',newline='\n')
s=(R/'tools/qualify_E987.py').read_text(encoding='utf8').replace("root=io.BASE+'/qualification/core'","root=io.BASE+'/qualification/core_v2'").replace("io.BASE+'/qualification.json'","io.BASE+'/qualification_v2.json'");ast.parse(s);(R/'tools/qualify_E987_v2.py').open('x',encoding='utf8',newline='\n').write(s)
for name in ['tools/freeze_E987.py','tools/close_E987.py']:
 p=R/name;s=p.read_text(encoding='utf8').replace("io.BASE+'/qualification.json'","io.BASE+'/qualification_v2.json'")
 if name.endswith('freeze_E987.py'):
  s=s.replace("'OP_E987_stage_preparation_v2'","'OP_E987_stage_preparation_v3','OP_E987_qualification_v2'").replace("['build','qualification','outer_qualification','presentation_preparation']","['build','outer_qualification','presentation_preparation']")
  s=s.replace("'OP_E987_stage_preparation_v1']:","'OP_E987_stage_preparation_v1','OP_E987_stage_preparation_v2','OP_E987_qualification_v1']:")
 else:
  s=s.replace("'OP_E987_stage_preparation_v2']+","'OP_E987_stage_preparation_v2','OP_E987_stage_preparation_v3','OP_E987_qualification_v1','OP_E987_qualification_v2']+").replace("['build','qualification','outer_qualification'","['build','outer_qualification'")
  s=s.replace("'OP_E987_stage_preparation_v1']:io.guard(tag)","'OP_E987_stage_preparation_v1','OP_E987_qualification_v1']:io.guard(tag)")
 ast.parse(s);p.write_text(s,encoding='utf8',newline='\n')
m=read('data/metadata/E987_stage_manifest.json')
for row in m['stages']:
 if row['phase']=='qualification':row.update(script='tools/qualify_E987_v2.py',version=2,guard_tag='OP_E987_qualification_v2')
 row['script_sha256']=sha(row['script'])
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
for row in m['stages']:assert A(m,row['phase'],R,False)==B(m,row['phase'],R,False)
(R/'data/metadata/E987_stage_manifest.json').write_text(json.dumps(m,indent=2)+'\n',encoding='utf8')
write('data/metadata/E987_prequalification_revision.json',dict(utc=now(),original_bindings=original,original_qualification_v1_failed_owned_outer_nonpass=True,cause='Mechanical source hashing called scientific spec validator before required readers; invalid owned spec crashed the controller instead of reaching two contract-refusal readers',change='Hashing now checks only source-root confinement; the independent required readers retain the full scientific spec contract',new_owned_core='results/E987/v1/qualification/core_v2',original_qualification_json_ABSENT=True,actual_source_requests=0,original_P0_partial=False,original_failed_outputs_and_guards_preserved=True))
(R/'data/metadata/E987_stage_preparation.json').write_text(json.dumps(dict(utc=now(),version=3,manifest_SHA256=sha('data/metadata/E987_stage_manifest.json'),ten_checked_OP007_stages=True,both_planners_agree=True,original_v1_and_v2_preserved_in_revision_archive=True,source_acquisition_separate_frozen_guard=dict(script='tools/acquire_E987.py',script_SHA256=sha('tools/acquire_E987.py'),guard_tag='OP_E987_source_v1',after_terminal_launch_and_authorization_before_final=True),no_actual_source_request=True),indent=2)+'\n',encoding='utf8')
print('E987 original owned nonpass-controller failure preserved; separate v2 owned qualification prepared before source/freeze.')
