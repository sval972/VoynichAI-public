from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E964_io as io
phase,role,config,out=sys.argv[1:];assert phase in ['window','claims']and role in ['A','B'];assert io.local(out).is_relative_to(R/io.BASE)
c=io.read(config);bindings={config:io.sha(config)}
try:
 if phase=='window':
  if set(c)!={'source_path','tool_plan_path'}:raise ValueError('window config schema')
  source=c['source_path'];plan=c['tool_plan_path'];assert io.local(source).is_relative_to(R/io.BASE)and plan=='data/metadata/E964_tool_plan.json'
  if role=='A':
   from tools.E964_project_A import project
  else:
   from tools.E964_project_B_v2 import project
  bindings.update({p:io.sha(p)for p in [source,plan]});result=dict(role=role,**project(io.read(source),io.read(plan)['calls'][0]))
 else:
  if role=='A':
   from tools.E964_claims_A import check
  else:
   from tools.E964_claims_B import check
  ledger=c['ledger_path'];bindings.update({p:io.sha(p)for p in [ledger,*c['frame_paths'].values(),c['window_audit_path'],c['reading_intent_path'],c['reading_return_path']]});frames={r:io.read(p)['result']for r,p in c['frame_paths'].items()};result=check(io.read(ledger),frames)
 status='COMPLETE';error=None
except (ValueError,TypeError,KeyError,UnicodeError,OverflowError)as e:result=None;status='SOURCE_CONTRACT_REFUSAL';error=type(e).__name__
io.write(out,dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),phase=phase,role=role,status=status,error_type=error,result=result,bindings=bindings))
print('E964 actor ended; source body not displayed.')
