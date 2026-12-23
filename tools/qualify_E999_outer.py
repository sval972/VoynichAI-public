from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E999_io as io
from tools.E999_qualification_helpers import inputs,fresh
root=io.BASE+'/qualification/outer';io.local(root).mkdir(parents=True,exist_ok=False);full=[];bad=[]
for kind,want in [('positive',True),('negative',False),('refusal',None),('nonpass',None)]:
 stem=root+'/'+kind;c,src,out,dest=inputs(stem,kind);h=io.sha(c);fresh(c,stem+'/entry');assert io.sha(c)==h and io.read(dest)['P0']=='PASS_SCOPED_PROVENANCE'and io.read(dest)['prediction_pass']is want;full.append(kind)
for kind in ['failure','missing','deadline','missing_config','existing_dest']:
 stem=root+'/'+kind;c,src,out,dest=inputs(stem);h=io.sha(c);requested=c
 if kind=='existing_dest':io.write(dest,dict(owned_marker=True));prior=io.sha(dest)
 if kind=='missing_config':requested=stem+'/MISSING.json'
 fresh(requested,stem+'/entry',False,kind if kind in ['failure','missing','deadline']else'');assert io.sha(c)==h
 if kind=='existing_dest':assert io.sha(dest)==prior
 else:assert not io.local(dest).exists()
 if kind in ['failure','missing','deadline']:
  t=io.read(c.removesuffix('.json')+'_controller_terminal.json');assert t['child_ended']and t['timeout']==(kind=='deadline')and(t['returncode']==0 if kind=='missing'else t['returncode']!=0)
 bad.append(kind)
io.write(io.BASE+'/outer_qualification.json',dict(status='PASS',fresh_full_outer_entries=full,failed_or_missing_or_deadline_controls=bad,exact_preexisting_config_outer=True,no_overwrite=True,all_owned_children_ended=True,no_actual_control_or_native_input=True));print('E999 exact outer positive/equivalent/refusal/contract and five failure checks PASS on owned data.')
