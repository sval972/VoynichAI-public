from pathlib import Path
import sys,os,json,hashlib
R=Path(__file__).resolve().parents[1];mode,source,out=sys.argv[1:];assert mode in ['producer','reference'] and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
destination=(R/out).resolve();qualification=destination.is_relative_to(R/'results/E891/v1/qualification');prefix=destination.parent/(mode+'_source_cache') if qualification else R/'cache/E891'/(mode+'_source_cache');assert prefix.is_relative_to(R) and not prefix.exists();prefix.mkdir(parents=True);sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
from tools import E891_io as io
from tools.E877_policy import Policy,redirect
environment=redirect(prefix.parent/(mode+'_environment'))
if qualification:assert io.synthetic(source);reg=io.read(source)['reg'];assert all(io.synthetic(s['path']) for s in reg['sources'])
else:assert source==io.REG and out==io.BASE+'/run/'+mode+'.json';io.verify();io.assert_permit();reg=io.read(io.REG)
if mode=='producer':from tools.E891_producer import interpret
else:from tools.E891_reference import interpret
def independent_json(raw):
 def pairs(items):
  value={}
  for k,v in items:
   if k in value:raise ValueError('DUPLICATE_KEY')
   value[k]=v
  return value
 return io.scalar(json.loads(raw.decode('utf8',errors='strict'),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('NONFINITE'))))
source_SHA256=io.sha(source);policy=Policy(R,[destination.parent,prefix,prefix.parent/(mode+'_environment')],read_roots=[R/'tools',destination.parent,prefix,prefix.parent/(mode+'_environment')],read_files=[io.local(s['path']) for s in reg['sources']]);start=io.now();policy.install();documents={};identities=[];diagnostic=None
try:
 for s in reg['sources']:
  p=io.local(s['path']);assert p.stat().st_size==s['bytes']<=reg['source_byte_cap']
  with p.open('rb') as stream:body=stream.read(reg['source_byte_cap']+1)
  h=hashlib.sha256(body).hexdigest();assert len(body)==s['bytes'] and h==s['SHA256'];identities.append(dict(label=s['label'],path=s['path'],bytes=len(body),SHA256=h));documents[s['label']]=io.decode(body) if mode=='producer' else independent_json(body)
 value=interpret(documents['producer'],documents['reference'],reg)
except (OSError,ValueError,AssertionError,UnicodeError,TypeError,KeyError):value=dict(ready=False,projection=None,diagnostic='FIXED_METADATA_IDENTITY_OR_JSON_REFUSED')
value.update(source_identities=identities,denied_audit_attempts=policy.denied,source_cache_pyc_count=len(list(prefix.rglob('*.pyc'))),no_network_requests_target_imports_or_API_queries=True)
assert not any(n in sys.modules for n in ['torch','open_clip','numpy','PIL','safetensors'])
io.write(out,dict(utc=io.now(),execution_start_utc=start,pid=os.getpid(),parent_pid=os.getppid(),mode=mode,source_SHA256=source_SHA256,value=value,SYNTHETIC_SOURCE_FREE_STAGE=qualification,source_cache_prefix=str(prefix),fresh_prefix_before_research_imports=True,isolated_no_site_no_bytecode=True,cache_environment=environment));print('E891 '+mode+' metadata receipt complete')
