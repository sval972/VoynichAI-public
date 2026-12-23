from pathlib import Path
import sys,os,json,hashlib
R=Path(__file__).resolve().parents[1];mode,source,out=sys.argv[1:];assert mode in ['producer','reference']and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
destination=(R/out).resolve();qualification=destination.is_relative_to(R/'results/E895/v1/qualification');prefix=destination.parent/(mode+'_source_cache')if qualification else R/'cache/E895'/(mode+'_source_cache');assert not prefix.exists();prefix.mkdir(parents=True);sys.pycache_prefix=str(prefix);sys.path.insert(0,str(R))
from tools import E895_io as io
from tools.E895_runtime import execute
from tools.E877_policy import Policy,redirect
environment=redirect(prefix.parent/(mode+'_environment'))
if qualification:inputs=io.read(source);reg=inputs['reg'];completion=inputs['completion'];aux=inputs['auxiliary'];assert io.synthetic(source)and all(io.synthetic(s['path'])for s in reg['sources'])
else:assert source==io.REG and out==io.BASE+'/run/'+mode+'.json';io.verify();io.assert_permit();reg=io.read(io.REG);completion=io.read('data/metadata/E895_configuration_completion.json');aux=io.read('data/metadata/E895_auxiliary_inputs.json')
input_hash=io.sha(source);files=[io.local(s['path'])for s in reg['sources']]+[io.local(reg[k])for k in ['original_configuration_path','completed_configuration_path']]+[io.local(p)for p in reg['artifact_bindings']]+[io.local(p)for p in reg['bindings']]+[io.local(p)for p in aux['original_run_provenance_bindings']]+[io.local(p)for p in aux['inventory_metadata_bindings']]+[Path(reg['BPE_asset']['path'])];policy=Policy(R,[destination.parent,prefix,prefix.parent/(mode+'_environment')],read_roots=[R/'tools',destination.parent,prefix,prefix.parent/(mode+'_environment'),*aux['ordered_software_read_roots']],read_files=files);start=io.now();policy.install();documents={};identities=[]
def parse(raw):
 if mode=='producer':return io.decode(raw)
 def pairs(items):
  d={}
  for k,v in items:
   if k in d:raise ValueError('DUPLICATE_KEY')
   d[k]=v
  return d
 return io.scalar(json.loads(raw.decode('utf8',errors='strict'),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('NONFINITE'))))
try:
 for s in reg['sources']:
  p=io.local(s['path']);assert p.stat().st_size==s['bytes']<=reg['source_byte_cap'];raw=p.read_bytes();assert len(raw)==s['bytes']and hashlib.sha256(raw).hexdigest()==s['SHA256'];documents[s['label']]=parse(raw);identities.append(s)
 for label,key,sha_value in [('configuration','original_configuration_path',reg['original_configuration_SHA256']),('completed','completed_configuration_path',completion['completed_SHA256'])]:
  p=io.local(reg[key]);assert p.stat().st_size<=reg['source_byte_cap']and io.sha(reg[key])==sha_value;documents[label]=parse(p.read_bytes())
 value=execute(documents,reg,mode,completion,qualification,inputs['inventory']if qualification else None)
except (OSError,ValueError,AssertionError,TypeError,KeyError,UnicodeError,AttributeError,MemoryError):value=dict(evaluation_complete=False,technical_ready=False,prediction_RAW4_MASKED4_all_unique_correct=None,baseline=None,alternate=[],model_views=[],diagnostic='FROZEN_RETAINED_EVALUATION_REFUSED',no_new_model_pixels_package_tokenizer_or_native_use=True)
value.update(source_identities=identities,denied_audit_attempts=policy.denied,source_cache_pyc_count=len(list(prefix.rglob('*.pyc'))));assert not any(n in sys.modules for n in ['torch','PIL','open_clip','numpy']);io.write(out,dict(utc=io.now(),execution_start_utc=start,pid=os.getpid(),parent_pid=os.getppid(),mode=mode,source_SHA256=input_hash,value=value,SYNTHETIC_SOURCE_FREE_STAGE=qualification,source_cache_prefix=str(prefix),fresh_prefix_before_research_imports=True,isolated_no_site_no_bytecode=True,cache_environment=environment));print('E895 '+mode+' retained-data evaluation receipt complete; no new inference')
