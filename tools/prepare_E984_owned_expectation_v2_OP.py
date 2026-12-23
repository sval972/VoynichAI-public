from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
base=R/'results/E984/v1/prequalification_v2';base.mkdir(parents=True,exist_ok=False)
paths=['tools/qualify_E984.py','tools/freeze_E984.py','tools/close_E984.py','data/metadata/E984_stage_manifest.json','data/metadata/E984_stage_preparation.json'];archives={}
for p in paths:
 out=base/Path(p).name;out.open('xb').write((R/p).read_bytes());archives[p]=dict(original_SHA256=sha(p),archive=out.relative_to(R).as_posix())
missing=['results/E984/v1/qualification.json','results/E984/v1/qualification/core','logs/storage_resume_2026_10_03/OP_E984_qualification_v1.log','logs/storage_resume_2026_10_03/OP_E984_qualification_v1_guard.json','logs/stage_dispatch/OP_E984_qualification_v1'];assert all(not(R/p).exists()for p in missing)
s=(R/'tools/qualify_E984.py').read_bytes().decode();needle="test('combining not normalized','é','e\\u0301')";assert needle in s;s=s.replace(needle,"test('combining not normalized','é','e\\u0301',want=False)").replace("root=io.BASE+'/qualification/core'","root=io.BASE+'/qualification/core_v2'").replace("io.BASE+'/qualification.json'","io.BASE+'/qualification_v2.json'");ast.parse(s);(R/'tools/qualify_E984_v2.py').open('xb').write(s.encode())
for name in ['freeze_E984.py','close_E984.py']:
 p=R/'tools'/name;s=p.read_bytes().decode().replace("io.BASE+'/qualification.json'","io.BASE+'/qualification_v2.json'")
 if name.startswith('freeze'):
  old="tags=['OP_E984_'+suffix+'_v1'for suffix in ['registration','code_preparation','stage_preparation','build','qualification','outer_qualification','presentation_preparation']]";assert old in s;s=s.replace(old,"tags=['OP_E984_'+suffix+('_v2'if suffix in ['stage_preparation','qualification']else'_v1')for suffix in ['registration','code_preparation','stage_preparation','build','qualification','outer_qualification','presentation_preparation']]")
 else:
  old="tag='OP_E984_'+suffix+'_v1';io.guard(tag)";assert old in s;s=s.replace(old,"tag='OP_E984_'+suffix+('_v2'if suffix in ['stage_preparation','qualification']else'_v1');io.guard(tag)")
  needle='no_clone_availability_or_rights_claim=True,';assert needle in s;s=s.replace(needle,needle+'conditional_original_missing_paths=io.read(\'data/metadata/E984_owned_expectation_revision.json\')[\'conditional_original_missing_paths\'],')
 ast.parse(s);p.write_bytes(s.encode())
m=read('data/metadata/E984_stage_manifest.json')
for row in m['stages']:
 if row['phase']=='qualification':row.update(script='tools/qualify_E984_v2.py',version=2,guard_tag='OP_E984_qualification_v2')
 row['script_sha256']=sha(row['script'])
(R/'data/metadata/E984_stage_manifest.json').write_text(json.dumps(m,indent=2)+'\n',encoding='utf8',newline='\n')
from tools.OP007_plan_A import plan as A
from tools.OP007_plan_B import plan as B
for row in m['stages']:assert A(m,row['phase'],R)==B(m,row['phase'],R)
write('data/metadata/E984_stage_preparation_v2.json',dict(utc=now(),manifest_SHA256=sha('data/metadata/E984_stage_manifest.json'),both_planners_agree=True,original_unrun_stage_editions_archived=True))
write('data/metadata/E984_owned_expectation_revision.json',dict(utc=now(),reason='One precomposed scalar to two different decomposed scalars has two optimal substitution/insertion orders at distance2, not a unique path',only_owned_fixture_expected_verdict_corrected=True,before_any_owned_qualification_or_actual_source_analysis=True,scientific_model_forecast_criteria_and_algorithms_unchanged=True,archives=archives,conditional_original_missing_paths=missing,no_original_P0_partial_invented=True))
print('E984 unrun owned Unicode expectation corrected; original editions/manifest preserved, qualified-stagev2 selected prospectively.')
