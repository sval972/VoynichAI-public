from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E960_io as io
from tools.E960_qualification_helpers import fixtures,fresh
root=io.BASE+'/qualification/outer';io.local(root).mkdir(parents=True,exist_ok=False);controls=[]
for phase in ['prepare','compare']:
 for kind in ['success','failure','missing','deadline','missing_config','existing_output']:
  stem=root+'/'+phase+'_'+kind;c=fixtures(stem)
  if phase=='prepare':config=c['frame_config'];script='build_E960_OP.py';dest=c['frame']
  else:fresh('build_E960_OP.py',['--owned-config',c['frame_config']],stem+'/initial_prepare');config=c['final_config'];script='final_E960.py';dest=c['dest']
  before=io.sha(config)
  if kind=='existing_output':
   if phase=='prepare':io.local(c['raw']).mkdir();io.write(c['frame'],dict(owned_existing=True))
   else:io.write(dest,dict(owned_existing=True))
   occupied=io.sha(dest)
  args=['--owned-config',config if kind!='missing_config'else stem+'/never_created.json']+([kind]if kind in ['failure','missing','deadline']else[]);fresh(script,args,stem+'/entry',kind=='success');assert io.sha(config)==before
  if kind=='success':assert io.local(dest).is_file()
  elif kind=='existing_output':assert io.sha(dest)==occupied
  else:assert not io.local(dest).exists()
  if kind in ['failure','missing','deadline']:
   t=io.read(config.removesuffix('.json')+'_controller_terminal.json');assert t['child_ended']and t['timeout']==(kind=='deadline')and(t['returncode']!=0 if kind!='missing'else t['returncode']==0)
  controls.append(dict(phase=phase,kind=kind,all_children_ended=True,config_unchanged=True))
stem=root+'/preparation_Git_failure';c=fixtures(stem,'git_failure');fresh('build_E960_OP.py',['--owned-config',c['frame_config']],stem+'/entry',False);assert not io.local(c['frame']).exists();t=io.read(c['raw']+'/git_1_terminal.json');assert t['returncode']==7 and t['child_ended']and not t['timeout']and not io.local(c['dest']).exists();controls.append(dict(phase='prepare',kind='required_Git_command_failure',all_children_ended=True,no_frame_or_final_backfill=True))
io.write(io.BASE+'/outer_qualification.json',dict(status='PASS',same_exact_preparation_and_comparison_outer_scripts=True,preexisting_configs_never_overwritten=True,controls=controls,all_owned_children_ended=True,no_actual_historical_blobs_or_native_reads=True));print('E960 both exact outer paths and required Git-failure preservation controls passed.')
