from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E962_io as io
from tools.E962_qualification_helpers import Q,reading,decisions
Q=Q+'/v2'
cases=[]
def launch(script,args,stem,ok):
 t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/'+script,*args],stem,60);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and (t['returncode']==0)is ok;cases.append(dict(script=script,args=args,success=ok,returncode=t['returncode']));return t
for name,c in [('positive',{}),('negative',{'text':'Owned noncipher page'}),('refused',{'status':403})]:
 prefix=Q+'/outer_'+name;case=prefix+'_case.json';rc=prefix+'_request.json';out=prefix+'_raw';io.write(case,c);io.write(rc,dict(version='E962_REQUEST_CONFIG_V1',out=out,fixture_case_path=case));before=io.sha(rc);launch('build_E962_OP.py',['--owned',rc],prefix+'_request_outer',True);assert io.sha(rc)==before
 wc=prefix+'_window.json';io.write(wc,dict(source_path=out+'/packet.json'));before=io.sha(wc);launch('final_E962.py',['--owned',wc],prefix+'_window_outer',True);assert io.sha(wc)==before;wa=wc.removesuffix('.json')+'_audit.json';static=reading(wa,prefix+'_reading',decisions(name=='positive',name=='positive'));before=io.sha(static);launch('close_E962_v2.py',['--owned-claims',static],prefix+'_claim_outer',True);assert io.sha(static)==before and io.read(io.read(static)['dest'])['prediction_pass']is(True if name=='positive'else None)
 # Exact outer refuses an occupied output; no overwrite of any completed result.
 launch('final_E962.py',['--owned',wc],prefix+'_window_duplicate',False)
for script,phase in [('build_E962_OP.py','request'),('final_E962.py','window'),('close_E962_v2.py','claims')]:
 for kind in ['failure','missing','deadline']:
  pre=Q+'/outerfault_'+phase+'_'+kind
  if phase=='request':
   case=pre+'_case.json';io.write(case,{});cfg=pre+'.json';out=pre+'_raw';io.write(cfg,dict(version='E962_REQUEST_CONFIG_V1',out=out,fixture_case_path=case));absent=out+'/packet.json'
  elif phase=='window':cfg=pre+'.json';io.write(cfg,dict(source_path=Q+'/source_positive/packet.json'));absent=pre+'_audit.json'
  else:
   cfg=reading(Q+'/flow_positive_window.json',pre+'_reading',decisions());absent=io.read(cfg)['dest']
  h=io.sha(cfg);launch(script,['--owned-claims'if phase=='claims'else'--owned',cfg,kind],pre+'_outer',False);assert io.sha(cfg)==h and not io.local(absent).exists()
for script in ['build_E962_OP.py','final_E962.py','close_E962_v2.py']:launch(script,['--owned-claims'if script=='close_E962_v2.py'else'--owned',Q+'/MISSING_'+script+'.json'],Q+'/missingconfig_'+script.replace('.py',''),False)
io.write(io.BASE+'/outer_qualification.json',dict(status='PASS',cases=cases,all_owned_children_ended=True,exact_preexisting_configs_and_exclusive_outputs=True,actual_request_not_run=True));print('E962 exact acquisition/window/claim outer checks PASS, no network.')
