from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E962_io as io
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
g=io.read('logs/storage_resume_2026_10_03/OP_E962_qualification_v1_guard.json');assert g['worker_returncode']!=0
assert not io.local(io.BASE+'/raw').exists()
replacements={
 'qualify_E962.py': [('from tools.E962_headers_A',"Q=Q+'/v2'\nfrom tools.E962_headers_A"),('io.decode(text)','io.decode(text.encode(\'utf8\'))')],
 'qualify_E962_outer.py': [('cases=[]',"Q=Q+'/v2'\ncases=[]")],
 'freeze_E962.py': [("'qualification','outer_qualification'","'qualification','outer_qualification'"),("for tag in tags:io.guard(tag)","tags=[t.replace('qualification_v1','qualification_v2').replace('stage_preparation_v1','stage_preparation_v2')for t in tags]\nfor tag in tags:io.guard(tag)"),("completed_freeze_guard_tag='OP_E962_freeze_v1'","completed_freeze_guard_tag='OP_E962_freeze_v2'")]
}
for name,reps in replacements.items():
 s=(R/'tools'/name).read_bytes().decode('utf8')
 for old,new in reps:assert old in s;s=s.replace(old,new)
 ast.parse(s);target='tools/'+name.removesuffix('.py')+'_v2.py';io.local(target).open('xb').write(s.encode())
path='data/metadata/E962_stage_manifest.json';io.local('data/metadata/E962_stage_manifest_initial_v1.json').open('xb').write(io.local(path).read_bytes());m=io.read(path)
for row in m['stages']:
 if row['phase']in ['qualification','outer_qualification','freeze']:
  row['version']=2;row['script']=row['script'].removesuffix('.py')+'_v2.py';row['script_sha256']=io.sha(row['script']);row['guard_tag']=row['guard_tag'].removesuffix('_v1')+'_v2'
for row in m['stages']:assert A(m,row['phase'],R,False)==B(m,row['phase'],R,False)
io.local(path).write_bytes((__import__('json').dumps(m,ensure_ascii=True,indent=2)+'\n').encode());io.write('data/metadata/E962_qualification_revision_v2.json',dict(utc=io.now(),original_failed_guard='logs/storage_resume_2026_10_03/OP_E962_qualification_v1_guard.json',cause='Owned strict JSON harness called byte decoder with str; AttributeError before full flows.',failed_original_preserved=True,new_qualification_root=io.BASE+'/qualification/v2',no_source_request_or_original_partial=True,manifest_initial_SHA256=io.sha('data/metadata/E962_stage_manifest_initial_v1.json'),manifest_current_SHA256=io.sha(path)));print('E962 qualification-v2 byte-input harness and isolated artifacts prepared, original failure retained.')
