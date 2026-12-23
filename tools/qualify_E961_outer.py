from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E961_io as io
from tools.E844_io import owned,WORKER
from tools.E961_reference import project
root=io.BASE+'/qualification/outer_v1';io.local(root).mkdir(exist_ok=False)
call=io.read('data/metadata/E961_tool_plan.json')['calls'][0]
base=dict(index=0,call_args=call,started_utc='2026-10-21T00:00:00Z',finished_utc='2026-10-21T00:00:01Z',return_value='Owned https://gallica.bnf.fr/ark:/12148/bpt6k12345/f1.item',tool_raised=False)
rows=[]
for name,e,stage,pred in [('positive',base,'CANDIDATE_LITERAL_URL_ONLY',True),('negative',{**base,'return_value':''},'NO_CANDIDATE_IN_REGISTERED_WINDOW',False),('refusal',{**base,'index':True},'NOT_READY_CONTRACT',None),('exception',{**base,'return_value':'Owned error','tool_raised':True},'SOURCE_TOOL_EXCEPTION',None)]:
 src=root+'/'+name+'_source.json';config=root+'/'+name+'_config.json';out=root+'/'+name+'_run';dest=root+'/'+name+'_final.json';io.write(src,e);io.write(config,dict(version='E961_IMMUTABLE_OUTER_V1',source=src,out=out,dest=dest));before=io.sha(config)
 t=owned([WORKER,'-I','-S','-B','-X','utf8','tools/final_E961.py','--owned-config',config],root+'/'+name+'_outer',60);io.write(root+'/'+name+'_outer_terminal.json',t)
 assert t['returncode']==0 and t['child_ended']and not t['timeout']and io.sha(config)==before
 a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']==stage and a['prediction_pass']is pred and a['all_owned_children_ended']
 if a['projection']is not None:assert a['projection']==project(e,call)
 rows.append(dict(name=name,config=config,config_SHA256=before,final=dest,final_SHA256=io.sha(dest)))
failures=[]
for name in ['failure','missing','deadline','missing_config','existing_final']:
 src=root+'/'+name+'_source.json';config=root+'/'+name+'_config.json';out=root+'/'+name+'_run';dest=root+'/'+name+'_final.json';io.write(src,base)
 if name!='missing_config':io.write(config,dict(version='E961_IMMUTABLE_OUTER_V1',source=src,out=out,dest=dest))
 if name=='existing_final':io.write(dest,dict(owned_existing_marker=True))
 before=io.sha(config)if io.local(config).exists()else None;prior=io.sha(dest)if io.local(dest).exists()else None
 cmd=[WORKER,'-I','-S','-B','-X','utf8','tools/final_E961.py','--owned-config',config]+([name]if name in ['failure','missing','deadline']else [])
 t=owned(cmd,root+'/'+name+'_outer',30);io.write(root+'/'+name+'_outer_terminal.json',t);assert t['returncode']!=0 and t['child_ended']and not t['timeout']
 assert(io.sha(config)if io.local(config).exists()else None)==before and(io.sha(dest)if io.local(dest).exists()else None)==prior
 if name in ['failure','missing','deadline']:
  inner=io.read(config.removesuffix('.json')+'_controller_terminal.json');assert inner['child_ended']
  assert inner['timeout']==(name=='deadline')and(inner['returncode']!=0 if name!='missing'else inner['returncode']==0)
 else:assert not io.local(config.removesuffix('.json')+'_controller_terminal.json').exists()
 failures.append(name)
io.write(io.BASE+'/outer_qualification.json',dict(utc=io.now(),status='PASS',same_exact_outer_script=True,preexisting_config_never_overwritten=True,fresh_full_outer_entries=rows,failed_or_missing_or_deadline_and_no_replacement_controls=failures,owned_fixtures_only=True,actual_permit_and_remote_backend_not_qualified_by_fixture=True,all_owned_children_ended=True,no_source_query_or_reading=True))
print('E961 exact outer pre-existing config four full finals and five failure/refusal controls PASS.')
