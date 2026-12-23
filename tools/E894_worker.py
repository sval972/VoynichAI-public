from pathlib import Path
import sys,os,json,hashlib
R=Path(__file__).resolve().parents[1];mode,source,out=sys.argv[1:];assert mode in ['producer','reference']and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
destination=(R/out).resolve();qualification=destination.is_relative_to(R/'results/E894/v1/qualification');prefix=destination.parent/(mode+'_source_cache')if qualification else R/'cache/E894'/(mode+'_source_cache');assert not prefix.exists();prefix.mkdir(parents=True);sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
from tools import E894_io as io
from tools.E877_policy import Policy,redirect
from tools.E894_runtime import execute
from tools.E894_contract import TraceCap
environment=redirect(prefix.parent/(mode+'_environment'))
if qualification:assert io.synthetic(source);reg=io.read(source)['reg'];assert all(io.synthetic(s['path'])for s in reg['sources'])and io.synthetic(reg['original_configuration_path'])
else:assert source==io.REG and out==io.BASE+'/run/'+mode+'.json';io.verify();io.assert_permit();reg=io.read(io.REG)
input_hash=io.sha(source);readfiles=[io.local(s['path'])for s in reg['sources']]+[io.local(reg['original_configuration_path'])]+[io.local(p)for p in reg['artifact_bindings']]+[Path(reg['BPE_asset']['path'])];policy=Policy(R,[destination.parent,prefix,prefix.parent/(mode+'_environment')],read_roots=[R/'tools',destination.parent,prefix,prefix.parent/(mode+'_environment')],read_files=readfiles);start=io.now();policy.install();documents={};identities=[];original_trace=sys.gettrace()
def independent(raw):
 def pairs(rows):
  d={}
  for k,v in rows:
   if k in d:raise ValueError('DUPLICATE_JSON_KEY')
   d[k]=v
  return d
 return io.scalar(json.loads(raw.decode('utf8',errors='strict'),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('NONFINITE'))))
try:
 for s in reg['sources']:
  path=io.local(s['path']);assert path.stat().st_size==s['bytes']<=reg['source_byte_cap'];raw=path.read_bytes();assert len(raw)==s['bytes']and hashlib.sha256(raw).hexdigest()==s['SHA256'];identities.append(s);documents[s['label']]=io.decode(raw)if mode=='producer'else independent(raw)
 cfg=io.local(reg['original_configuration_path']);assert cfg.stat().st_size<=reg['source_byte_cap']and io.sha(reg['original_configuration_path'])==reg['original_configuration_SHA256'];documents['configuration']=io.decode(cfg.read_bytes())if mode=='producer'else independent(cfg.read_bytes());value=execute(documents,reg,mode,qualification)
except TraceCap:value=dict(ready=False,projection=None,diagnostic='TRACE_EVENT_CAP_REFUSED',original_validator_unmodified=True,no_target_import_model_or_pixel_decode=True)
except (OSError,ValueError,AssertionError,TypeError,KeyError,UnicodeError):value=dict(ready=False,projection=None,diagnostic='RETAINED_VALIDATOR_DIAGNOSIS_REFUSED',original_validator_unmodified=True,no_target_import_model_or_pixel_decode=True)
assert sys.gettrace()is original_trace;value.update(source_identities=identities,denied_audit_attempts=policy.denied,source_cache_pyc_count=len(list(prefix.rglob('*.pyc'))),no_network_target_imports_native_API_or_model=True);assert not any(n in sys.modules for n in ['torch','open_clip','PIL','numpy']);io.write(out,dict(utc=io.now(),execution_start_utc=start,pid=os.getpid(),parent_pid=os.getppid(),mode=mode,source_SHA256=input_hash,value=value,SYNTHETIC_SOURCE_FREE_STAGE=qualification,source_cache_prefix=str(prefix),fresh_prefix_before_research_imports=True,isolated_no_site_no_bytecode=True,cache_environment=environment));print('E894 '+mode+' bounded diagnostic receipt complete; no scores disclosed')
