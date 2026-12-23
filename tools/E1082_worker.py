from pathlib import Path
import sys,os,time,importlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1082_io as io
role,config,dest=sys.argv[1:4];owned=sys.argv[4:] == ['OWNED'];assert role in ['A','B'];c=io.read(config);source=c['source'];s=io.read(io.SPEC)
if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
else:
 io.verify();io.guard('OP_E1082_launch_gate_v1');assert io.config_paths(c,config,dest.rsplit('/',1)[0])and dest.endswith('/'+role+'.json')
fault=c.get('faults',{}).get(role)if owned else None
if fault=='failure':sys.exit(17)
if fault=='missing':sys.exit(0)
if fault=='deadline':time.sleep(2)
assert io.local(source).stat().st_size==c['source_bytes']<=io.source_cap(c,s)and io.sha(source)==c['source_SHA256'];raw=io.local(source).read_bytes();status='COMPLETE';projection=None;err=None
try:
 if c['mode']=='DELIVERY':
  target=next(t for t in s['targets']if t['role']==c['target_role'])
  active=c.get('owned_spec',dict(s,**target))if owned else dict(s,**target)
  projection=importlib.import_module('tools.E1071_delivery_'+role).inspect(raw,active)
 else:
  assert c['mode']=='OBSERVATION'
  projection=importlib.import_module('tools.E1082_projection_'+role).inspect(raw,s)
except Exception as e:status='CONTRACT_REFUSAL';err=type(e).__name__
assert io.sha(source)==c['source_SHA256']
if fault=='disagreement'and projection is not None:projection=dict(projection,primary=not projection['primary'])
assert len(__import__('json').dumps(dict(status=status,projection=projection),ensure_ascii=True).encode('ascii'))<=s['private_result_cap'];ledger=dest[:-5]+'_ledger.json';io.write(ledger,dict(status=status,projection=projection));io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,private_error_class=err,source_identity_after=True,ledger=dict(path=ledger,SHA256=io.sha(ledger))))
