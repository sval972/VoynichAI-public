from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E967_io as io
from tools.E967_qualification_helpers import Q
root=Q+'/outer';io.local(root).mkdir(parents=True,exist_ok=False);rows=[]
def launch(script,args,stem,ok):
 t=io.owned([io.WORKER,'-I','-S','-B','-X','utf8','tools/'+script,*args],stem,60);io.write(stem+'_terminal.json',t);assert t['child_ended']and not t['timeout']and(t['returncode']==0)is ok;rows.append(dict(script=script,args=args,success=ok));return t
for name,c,want in [('positive',{},True),('negative',dict(status=200,headers=[]),False),('transport',dict(transport=True),None)]:
 prefix=root+'/'+name;case=prefix+'_case.json';rc=prefix+'_request.json';raw=prefix+'_raw';io.write(case,c);io.write(rc,dict(version='E967_REQUEST_CONFIG_V1',out=raw,fixture_case_path=case));h=io.sha(rc);launch('build_E967_OP.py',['--owned',rc],prefix+'_request_outer',True);assert io.sha(rc)==h
 cfg=prefix+'_analysis.json';out=prefix+'_run';dest=prefix+'_final.json';io.write(cfg,dict(version='E967_IMMUTABLE_OUTER_V1',source=raw+'/packet.json',out=out,dest=dest));h=io.sha(cfg);launch('final_E967.py',['--owned',cfg],prefix+'_analysis_outer',True);assert io.sha(cfg)==h and io.read(dest)['prediction_pass']is want
 launch('final_E967.py',['--owned',cfg],prefix+'_occupied',False)
for phase,script in [('request','build_E967_OP.py'),('analysis','final_E967.py')]:
 for kind in ['failure','missing','deadline']:
  prefix=root+'/fault_'+phase+'_'+kind;cfg=prefix+'.json'
  if phase=='request':case=prefix+'_case.json';io.write(case,{});out=prefix+'_raw';io.write(cfg,dict(version='E967_REQUEST_CONFIG_V1',out=out,fixture_case_path=case));absent=out+'/packet.json'
  else:io.write(cfg,dict(version='E967_IMMUTABLE_OUTER_V1',source=Q+'/core/positive/packet.json',out=prefix+'_run',dest=prefix+'_final.json'));absent=prefix+'_final.json'
  h=io.sha(cfg);launch(script,['--owned',cfg,kind],prefix+'_outer',False);assert io.sha(cfg)==h and not io.local(absent).exists()
for phase,script in [('request','build_E967_OP.py'),('analysis','final_E967.py')]:launch(script,['--owned',root+'/MISSING_'+phase+'.json'],root+'/missing_'+phase,False)
io.write(io.BASE+'/outer_qualification.json',dict(status='PASS',cases=rows,exact_preexisting_config_entries=True,all_owned_children_ended=True,no_actual_request=True));print('E967 exact acquisition/metadata outer checks PASS; owned source stubs only.')
