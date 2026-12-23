from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E962_io as io
phase,role,config,out=sys.argv[1:];assert phase in ['window','claims']and role in ['A','B']and io.local(out).is_relative_to(R/io.BASE);c=io.read(config);bindings={config:io.sha(config)}
try:
 if phase=='window':
  if set(c)!={'source_path'}or not io.local(c['source_path']).is_relative_to(R/io.BASE):raise ValueError('window config')
  source=c['source_path'];bindings.update({p.relative_to(R).as_posix():io.sha(p.relative_to(R))for p in io.local(source).parent.iterdir()if p.is_file()})
  if role=='A':
   from tools.E962_project_A import project
  else:
   from tools.E962_project_B import project
  result=dict(role=role,**project(source))
 else:
  if role=='A':
   from tools.E962_claims_A import check
  else:
   from tools.E962_claims_B import check
  bindings.update({p:io.sha(p)for p in [c['ledger_path'],c['window_audit_path'],c['reading_intent_path'],c['reading_return_path'],*c['frame_paths'].values()]});frames={r:io.read(p)['result']for r,p in c['frame_paths'].items()};result=check(io.read(c['ledger_path']),frames)
 status='COMPLETE';error=None
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError)as e:result=None;status='SOURCE_CONTRACT_REFUSAL';error=type(e).__name__
io.write(out,dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),phase=phase,role=role,status=status,error_type=error,result=result,bindings=bindings));print('E962 bounded source-window/claim actor ended; no body displayed.')
