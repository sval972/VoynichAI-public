from pathlib import Path
import sys,os,time,importlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1071_io as io
role,config,dest=sys.argv[1:4];owned=sys.argv[4:] == ['OWNED'];assert role in ['A','B'];c=io.read(config);source=c['source'];s=io.read(io.SPEC)
if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
else:
 io.verify();io.guard('OP_E1071_launch_gate_v1');assert(config,dest)==((io.BASE+'/delivery_config.json',io.BASE+'/delivery_run/'+role+'.json')if c.get('mode')=='DELIVERY'else(io.BASE+'/analysis_config.json',io.BASE+'/run/'+role+'.json'))
fault=c.get('faults',{}).get(role)if owned else None
if fault=='failure':sys.exit(17)
if fault=='missing':sys.exit(0)
if fault=='deadline':time.sleep(2)
assert io.local(source).stat().st_size==c['source_bytes']<=(s['capture_cap']if c.get('mode')=='DELIVERY'else s['body_cap'])and io.sha(source)==c['source_SHA256'];raw=io.local(source).read_bytes();status='COMPLETE';projection=None;err=None
try:projection=importlib.import_module(('tools.E1071_delivery_'if c.get('mode')=='DELIVERY'else'tools.E1070_projection_')+role).inspect(raw,c.get('owned_spec',s)if owned else s)
except Exception as e:status='CONTRACT_REFUSAL';err=type(e).__name__
assert io.sha(source)==c['source_SHA256']
if fault=='disagreement'and projection is not None:projection=dict(projection,primary=not projection['primary'])
assert len(__import__('json').dumps(dict(status=status,projection=projection),ensure_ascii=True).encode('ascii'))<=s['private_result_cap'];ledger=dest[:-5]+'_ledger.json';io.write(ledger,dict(status=status,projection=projection));io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,private_error_class=err,source_identity_after=True,ledger=dict(path=ledger,SHA256=io.sha(ledger))))
