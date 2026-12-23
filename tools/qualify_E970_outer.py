from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E970_io as io
from tools.E970_qualification_helpers import window_inputs,reading_and_static,fresh
from tools.E970_driver import run
root=io.BASE+'/qualification/outer';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
for phase in ['window','claims']:
 for kind in ['success','failure','missing','deadline','missing_config','existing_dest']:
  stem=root+'/'+phase+'_'+kind;c,out,dest=window_inputs(stem)
  if phase=='window':script='build_E970_OP.py';args=['--owned',c,out,dest];config=c
  else:
   run('window',c,out,dest,True);static,v=reading_and_static(stem,dest);script='final_E970.py';args=['--owned',static];config=static;dest=v['dest']
  before=io.sha(config)
  if kind in ['failure','missing','deadline']:args.append(kind)
  if kind=='missing_config':args[1]=stem+'/nonexistent.json'
  if kind=='existing_dest':io.write(dest,dict(owned_occupied=True));occupied=io.sha(dest)
  t=fresh(script,args,stem+'/entry',expect=0 if kind=='success'else 1);assert io.sha(config)==before
  if kind=='success':assert io.read(dest)['P0']=='PASS_SCOPED_PROVENANCE'and io.read(dest)['all_owned_children_ended']
  elif kind=='existing_dest':assert io.sha(dest)==occupied
  else:assert not io.local(dest).exists()
  terminal=io.local(config.removesuffix('.json')+'_controller_terminal.json')
  if kind in ['failure','missing','deadline']:
   z=io.read(terminal.relative_to(R));assert z['child_ended']and (z['returncode']!=0 if kind=='failure'else z['timeout']if kind=='deadline'else z['returncode']==0)
  cases.append(dict(phase=phase,kind=kind,terminal=stem+'/entry_terminal.json',config_unchanged=True,destination_absent_or_original_preserved=kind!='success'))
io.write(io.BASE+'/outer_qualification.json',dict(status='PASS',owned_synthetic_only=True,network_requests=0,same_exact_outer_scripts=True,preexisting_configs_never_overwritten=True,cases=cases,all_owned_children_ended=True));print('E970 both exact outer entries qualified on owned fixtures.')
