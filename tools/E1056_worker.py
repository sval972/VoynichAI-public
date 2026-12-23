from pathlib import Path
import sys,os,time,importlib,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1056_io as io
role,config,dest=sys.argv[1:4];owned=len(sys.argv)==5 and sys.argv[4]=='OWNED';assert role in ['A','B'];c=io.read(config);spec=c['problem'];io.validate(spec,owned)
if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
else:
 io.verify();io.guard('OP_E1056_launch_gate_v1');assert c==dict(problem=io.read(io.SPEC))and config==io.BASE+'/actual_config.json'and dest==io.BASE+'/run/'+role+'.json'
fault=c.get('faults',{}).get(role)if owned else None
if fault=='failure':sys.exit(17)
if fault=='missing':sys.exit(0)
if fault=='deadline':time.sleep(2)
io.packages();status='COMPLETE';value=None;error=None
try:
 if spec['source_bytes']>spec['source_cap']:raise ValueError('source byte cap')
 module=importlib.import_module('tools.E1056_directory_A'if role=='A'else'tools.E1056_directory_B_v2');value=module.inspect(io.local(spec['source']),spec)
except Exception as e:status='CONTRACT_REFUSAL';error=type(e).__name__
io.after(spec)
if fault=='disagreement'and value is not None:
 value=dict(value,common=dict(entries=[dict(ordinal=0,key='OWNED_DIFFERENT')],named_entry_count=1,zero_named_entries=False))
ledger=dest[:-5]+'_ledger.json';payload=dict(status=status,projection=value)
raw=json.dumps(payload,sort_keys=True,separators=(',',':')).encode('ascii');assert len(raw)<=spec['result_cap'];io.write(ledger,payload);io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=value,private_error_class=error,source_identity_after=True,ledger=dict(path=ledger,SHA256=io.sha(ledger))))
print('E1056 metadata actor ended; no source names/body displayed.')
