from pathlib import Path
import sys,os,time,importlib,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1058_io as io
role,config,dest=sys.argv[1:4];owned=sys.argv[4:]==['OWNED'];assert role in ['A','B'];c=io.read(config);io.validate(c,owned);s=io.read(io.SPEC)
if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
else:io.verify();io.guard('OP_E1058_launch_gate_v1');assert config==io.BASE+'/actual_config.json'and dest==io.BASE+'/run/'+role+'.json'
fault=c.get('faults',{}).get(role)if owned else None
if fault=='failure':sys.exit(17)
if fault=='missing':sys.exit(0)
if fault=='deadline':time.sleep(2)
selector=importlib.import_module('tools.E1058_selector_'+role);algebra=importlib.import_module('tools.E1058_algebra_'+role);status='COMPLETE';projection=[];error=None
try:
 for source in c['sources']:
  profiles=selector.select(source['path'],c['split']['path'],s['levels']);projection.append(dict(view=Path(source['path']).stem,design=algebra.calculate(profiles,s['levels'])))
except Exception as e:status='INPUT_CONTRACT_REFUSAL';projection=None;error=type(e).__name__
io.validate(c,owned)
if fault=='disagreement'and projection is not None:projection[0]['design']['rank']+=1
if fault=='wrong_pid':pid=os.getpid()+1
else:pid=os.getpid()
ledger=dest[:-5]+'_ledger.json';payload=dict(status=status,projection=projection);assert len(json.dumps(payload).encode())<=2**20;io.write(ledger,payload);io.write(dest,dict(role=role,pid=pid,parent_pid=os.getppid(),status=status,projection=projection,private_error_class=error,source_identity_after=True,ledger=dict(path=ledger,SHA256=io.sha(ledger))))
