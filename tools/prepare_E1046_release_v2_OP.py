from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
assert not(R/'data/metadata/E1046_code_freeze.json').exists()and not(R/'results/E1046/v1/run').exists();config='results/E1046/v1/actual_config.json';assert read(config)==dict(problem=read('data/metadata/E1046_input_spec.json'))
originals={};copies={};names=['io','data','audit','worker','driver','owned','lifecycle','finish']
for name in names:
 old='tools/E1046_'+name+'.py';new='tools/E1046_'+name+'_v2.py';originals[old]=sha(old);s=(R/old).read_text()
 for dep in names:s=s.replace('E1046_'+dep,'E1046_'+dep+'_v2')
 if name=='io':
  s=s.replace("FREEZE='data/metadata/E1046_code_freeze.json'","FREEZE='data/metadata/E1046_code_freeze_v2.json'");s=s.replace(' prior()',' prior()\n assert not local(\'data/metadata/E1046_code_freeze.json\').exists()')
 if name=='driver':s=s.replace('tools/E1046_worker.py','tools/E1046_worker_v2.py')
 if name=='lifecycle':
  s=s.replace('E1046_qualification.json','E1046_qualification_v2.json').replace('OP_E1046_qualification_v1','OP_E1046_qualification_v2').replace('OP_E1046_freeze_v1','OP_E1046_freeze_v2')
  oldwrite="io.write(io.BASE+'/actual_config.json',dict(problem=io.read(io.SPEC)))";assert s.count(oldwrite)==1;s=s.replace(oldwrite,"assert io.read(io.BASE+'/actual_config.json')==dict(problem=io.read(io.SPEC))")
  oldflat="{d[k]for d in io.read(io.SPEC)['inputs'].values()for k in ['path','receipt']}";assert s.count(oldflat)==1;s=s.replace(oldflat,"{d[k]for ds in io.read(io.SPEC)['inputs'].values()for d in ds.values()for k in ['path','receipt']}")
 ast.parse(s);(R/new).open('x',encoding='utf8',newline='\n').write(s);copies[new]=sha(new)
old='tools/qualify_E1046.py';new='tools/qualify_E1046_v2.py';originals[old]=sha(old);s=(R/old).read_text()
for dep in names:s=s.replace('E1046_'+dep,'E1046_'+dep+'_v2')
s=s.replace("root=io.BASE+'/qualification/v1'","root=io.BASE+'/qualification/v2'").replace('data/metadata/E1046_qualification.json','data/metadata/E1046_qualification_v2.json');ast.parse(s);(R/new).open('x',encoding='utf8',newline='\n').write(s);copies[new]=sha(new)
for filename,fn in [('freeze_E1046_v2.py','freeze'),('issue_E1046_launch_v2.py','launch'),('prepare_E1046_reading_v2.py','prepare'),('record_E1046_reading_v2.py','record'),('close_E1046_v2.py','close')]:
 p='tools/'+filename;(R/p).open('x',encoding='utf8',newline='\n').write('from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1046_lifecycle_v2 import '+fn+'\n'+fn+'()\n');copies[p]=sha(p)
assert all(sha(p)==h for p,h in originals.items())
write('data/metadata/E1046_release_freeze_v2_preservation_note.json',dict(utc=now(),failure='Original flat-descriptor freeze dependency comprehension failed on nested feature/prediction descriptors.',original_failed_guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_E1046_freeze_v1_guard.json'),original_failure_log_SHA256=sha('logs/storage_resume_2026_10_03/OP_E1046_freeze_v1.log'),original_config=config,original_config_SHA256=sha(config),original_config_retained_not_overwritten=True,original_missing_freeze='data/metadata/E1046_code_freeze.json',original_missing_freeze_remains_absent=True,active_freeze='data/metadata/E1046_code_freeze_v2.json',active_qualification='data/metadata/E1046_qualification_v2.json',active_freeze_guard='OP_E1046_freeze_v2',original_modules_unchanged=originals,new_modules=copies,actual_source_grouping_runs=0,partitions_statistics_forecasts_and_inputs_unchanged=True,not_a_source_stage_P0_partial=True))
print('E1046 corrected v2 namespace prepared; original modules/config/failure retained, original freeze remains absent; source grouping0.')
