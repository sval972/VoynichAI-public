from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E959_io as io
from tools.E959_qualification_helpers import inputs,fresh
root=io.BASE+'/qualification/outer';io.local(root).mkdir(parents=True,exist_ok=False);full=[];failure=[]
for name,P1,pred in [('positive','EXACT_TERMINAL_ROLE_RANGES_VERIFIED',True),('negative','EXACT_TERMINAL_ROLE_RANGES_CONTRADICTED',False),('refusal','NOT_READY_CONTRACT',None),('undefined','EXACT_TERMINAL_ROLE_RANGES_VERIFIED',True)]:
 stem=root+'/'+name;source,config,out,dest=inputs(stem,name);before=io.sha(config);fresh('final_E959.py',['--owned-config',config],stem+'/entry');v=io.read(dest);assert v['P0']=='PASS_SCOPED_PROVENANCE'and v['P1']==P1 and v['prediction_pass']is pred and v['all_owned_children_ended']and io.sha(config)==before;full.append(dict(name=name,config=config,final=dest))
for name in ['failure','missing','deadline','missing_config','existing_final']:
 stem=root+'/'+name;source,config,out,dest=inputs(stem);before=io.sha(config)
 if name=='existing_final':io.write(dest,dict(owned_occupied=True));occupied=io.sha(dest)
 args=['--owned-config',config if name!='missing_config'else stem+'/never_created.json']+([name]if name in ['failure','missing','deadline']else[]);fresh('final_E959.py',args,stem+'/entry',False);assert io.sha(config)==before
 if name=='existing_final':assert io.sha(dest)==occupied
 else:assert not io.local(dest).exists()
 if name in ['failure','missing','deadline']:
  t=io.read(config.removesuffix('.json')+'_controller_terminal.json');assert t['child_ended']and t['timeout']==(name=='deadline')and(t['returncode']!=0 if name!='missing'else t['returncode']==0)
 failure.append(name)
io.write(io.BASE+'/outer_qualification.json',dict(status='PASS',same_exact_outer_script=True,preexisting_configs_never_overwritten=True,fresh_full_outer_flows=full,failure_refusal_controls=failure,all_owned_children_ended=True,no_main_grid=True));print('E959 exact outer complete and failure/refusal cases passed without rewriting configs.')
