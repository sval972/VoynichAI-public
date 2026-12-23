from pathlib import Path
import sys,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1059_io as io
role,config,dest=sys.argv[1:4];owned=sys.argv[4:]==['OWNED'];assert role in ['A','B'];c=io.read(config);io.validate(c,owned)
if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
else:io.verify();io.guard('OP_E1059_launch_gate_v1');assert config==io.BASE+'/actual_config.json'and dest==io.BASE+'/run/'+role+'.json'
fault=c['faults'].get(role)if owned else None
if fault=='failure':sys.exit(17)
if fault=='missing':sys.exit(0)
if fault=='deadline':time.sleep(2)
status='COMPLETE';value=None;error=None
try:
 if role=='A':
  from tools.E1059_builder_A import build
  value=build(c['plan'])
 else:
  from tools.E1059_auditor_B import audit
  value=audit(c['plan'])
except Exception as e:status='CONTRACT_REFUSAL';error=type(e).__name__
io.validate(c,owned)
if fault=='disagreement'and value is not None:value['total_claims']+=1
io.write(dest,dict(role=role,pid=os.getpid()+1 if fault=='wrong_pid'else os.getpid(),parent_pid=os.getppid(),status=status,projection=value,private_error_class=error,input_identity_after=True))
