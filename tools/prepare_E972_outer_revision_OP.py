from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
assert read('logs/storage_resume_2026_10_03/OP_E972_outer_qualification_v1_guard.json')['worker_returncode']==1 and not(R/'data/metadata/E972_code_freeze.json').exists()and not(R/'results/E972/v1/raw').exists()
s=(R/'tools/qualify_E972_outer.py').read_bytes().decode().replace('https://www.e-rara.ch/zut/content/titleinfo/12345','https://de-crypt.org/owned/fixture/12345').replace("qualification/outer_v1'","qualification/outer_v2'");ast.parse(s);(R/'tools/qualify_E972_outer_v2.py').open('xb').write(s.encode())
s=(R/'tools/freeze_E972.py').read_bytes().decode().replace('OP_E972_stage_preparation_v1','OP_E972_stage_preparation_v2').replace('OP_E972_outer_qualification_v1','OP_E972_outer_qualification_v2').replace('OP_E972_freeze_v1','OP_E972_freeze_v2');ast.parse(s);(R/'tools/freeze_E972_v2.py').open('xb').write(s.encode())
mp='data/metadata/E972_stage_manifest.json';old=(R/mp).read_bytes();(R/'data/metadata/E972_stage_manifest_v1_preserved.json').open('xb').write(old);m=read(mp)
for row in m['stages']:
 if row['phase']in ['outer_qualification','freeze']:
  row['version']=2;row['script']=row['script'].removesuffix('.py')+'_v2.py';row['guard_tag']=row['guard_tag'].removesuffix('_v1')+'_v2';row['script_sha256']=sha(row['script'])
for row in m['stages']:assert A(m,row['phase'],R,False)==B(m,row['phase'],R,False)
(R/mp).write_bytes((__import__('json').dumps(m,indent=2)+'\n').encode())
write('data/metadata/E972_outer_revision.json',dict(utc=now(),original_qualification_guard_returncode=1,original_positive_fixture_wrong_domain=True,source_predicate_correctly_rejected_old_domain=True,original_qual_script_and_partial_outputs_retained=True,original_manifest_archive_SHA256=sha('data/metadata/E972_stage_manifest_v1_preserved.json'),new_outer='tools/qualify_E972_outer_v2.py',new_freezer='tools/freeze_E972_v2.py',new_manifest_SHA256=sha(mp),query_grammar_and_decision_unchanged=True,before_source_or_freeze=True));print('E972 prospective owned-fixture correction/new outer+freeze v2 manifest; original failure retained.')
