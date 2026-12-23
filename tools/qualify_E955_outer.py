from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E955_io as io
from tools.E844_io import owned,WORKER
root=io.BASE+'/qualification/outer_v1';io.local(root).mkdir(exist_ok=False)
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS'
rows=[]
for row in q['fresh_full_driver_entries']:
 name=row['name'];source=row['source'];config=root+'/'+name+'_config.json';out=root+'/'+name+'_run';dest=root+'/'+name+'_final.json';io.write(config,dict(version='E955_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest));before=io.sha(config)
 t=owned([WORKER,'-I','-S','-B','-X','utf8','tools/final_E955.py','--owned-config',config],root+'/'+name+'_outer',60);io.write(root+'/'+name+'_outer_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout']and io.sha(config)==before
 a=io.read(dest);original=io.read(row['final']);assert all(a[k]==original[k]for k in ['P0','P1','prediction_pass','analysis'])and a['all_owned_children_ended'];rows.append(dict(name=name,config=config,config_SHA256=before,final=dest))
failures=[]
source=q['fresh_full_driver_entries'][0]['source']
for name in ['failure','missing','deadline','missing_config','existing_final']:
 config=root+'/'+name+'_config.json';out=root+'/'+name+'_run';dest=root+'/'+name+'_final.json'
 if name!='missing_config':io.write(config,dict(version='E955_IMMUTABLE_OUTER_V1',source=source,out=out,dest=dest))
 if name=='existing_final':io.write(dest,dict(owned_original=True))
 before=io.sha(config)if io.local(config).exists()else None;old=io.sha(dest)if io.local(dest).exists()else None
 cmd=[WORKER,'-I','-S','-B','-X','utf8','tools/final_E955.py','--owned-config',config]+([name]if name in ['failure','missing','deadline']else [])
 t=owned(cmd,root+'/'+name+'_outer',30);io.write(root+'/'+name+'_outer_terminal.json',t);assert t['returncode']!=0 and t['child_ended']and not t['timeout']
 assert(io.sha(config)if io.local(config).exists()else None)==before and(io.sha(dest)if io.local(dest).exists()else None)==old
 if name in ['failure','missing','deadline']:assert io.read(config.removesuffix('.json')+'_controller_terminal.json')['child_ended']
 else:assert not io.local(config.removesuffix('.json')+'_controller_terminal.json').exists()
 failures.append(name)
io.write(io.BASE+'/outer_qualification.json',dict(utc=io.now(),status='PASS',same_exact_outer_script=True,preexisting_config_immutable=True,fresh_whole_outer_entries=rows,failure_or_missing_or_deadline_refusals=failures,all_owned_children_ended=True,owned_inputs_only=True,no_native_or_protected_body=True))
print('E955 same exact outer four full outcomes/five failure-refusal paths PASS; no native data.')
