from pathlib import Path
import sys,os,types,hashlib,importlib,re
from importlib.machinery import ModuleSpec
from email.parser import HeaderParser
from tools import E883_io as io
from tools.E883_policy import Policy,redirect,ProcessObservationCap
from tools.E874_producer import file_identity
def canonical(path):return Path(path).resolve().as_posix()
def fixed_path(sites):
 keys={canonical(p).casefold() for p in sites};kept=[]
 for value in sys.path:
  normalized=canonical(value).casefold()
  if normalized in keys:continue
  if 'site-packages'in normalized:raise ValueError('unexpected initial site-packages path')
  kept.append(value)
 sys.path[:]=kept+sites
def metadata(reg):
 records=[]
 for p in reg['profiles']:
  raw=Path(p['METADATA_path']).read_bytes();h=hashlib.sha256(raw).hexdigest();assert h==p['METADATA_SHA256'];headers=HeaderParser().parsestr(raw.decode('utf8'));assert len(headers.get_all('Name',[]))==len(headers.get_all('Version',[]))==1 and re.sub('[-_.]+','-',headers['Name']).lower()==p['name'] and headers['Version']==p['version'];records.append(dict(name=p['name'],version=headers['Version'],METADATA_SHA256=h))
 return records
def primary(module,target,index):
 values=vars(module);filename=values.get('__file__');assert isinstance(filename,str);path=canonical(filename);assert path==target['expected_path'] and path.casefold()in index
 entry=index[path.casefold()];n,h,_=file_identity(Path(path),entry['bytes']);assert n==entry['bytes'] and h==entry['SHA256']==target['SHA256']
 version=values.get('__version__');present='__version__'in values;expected=target['code_version_expectation'];kind=type(version);supported=isinstance(version,str) or kind in [int,bool,type(None)]
 verdict='UNKNOWN_ABSENT' if not present else 'MATCH' if isinstance(version,str) and str(version)==expected else 'MISMATCH_OR_UNSUPPORTED_TYPE'
 return dict(module=target['module'],distribution=target['distribution'],path=path,bytes=n,SHA256=h,metadata_version=target['version'],code_version_expectation=expected,version_attribute=None if not present else str(version) if isinstance(version,str) else version if supported else None,version_attribute_type=None if not present else kind.__module__+'.'+kind.__qualname__,unsupported_value_omitted=bool(present and not supported),version_attribute_status=verdict)
def record_primary(module,target,index,rows):
 row=primary(module,target,index);rows.append(row)
 if row['version_attribute_status']=='MISMATCH_OR_UNSUPPORTED_TYPE':raise ValueError('primary version attribute mismatch:'+target['module'])
 return row

def module_files(index,sites,modules=None):
 rows=[];seen={};stdlib=[Path(sys.base_prefix).resolve()];tools=io.R/'tools'
 for name,module in sorted(list(sys.modules.items()) if modules is None else modules):
  if not isinstance(module,types.ModuleType):continue
  values=vars(module);spec=values.get('__spec__');origin=vars(spec).get('origin') if isinstance(spec,ModuleSpec) else None;filename=values.get('__file__')
  if origin in ['built-in','frozen']:rows.append(dict(module=name,kind=origin,file_hint=filename if isinstance(filename,str) else None));continue
  if not isinstance(filename,str):rows.append(dict(module=name,kind='NONFILE'));continue
  path=Path(filename).resolve();selected=any(path.is_relative_to(Path(site)) for site in sites);entry=index.get(path.as_posix().casefold())
  if selected:
   row=dict(module=name,kind='SELECTED_SITE_FILE',path=path.as_posix(),inventory_match=False,bytes=None,SHA256=None,issue=None)
   if entry is None:row['issue']='UNEXPECTED_SELECTED_FILE_NOT_ADMITTED';rows.append(row);continue
   key=path.as_posix().casefold()
   try:
    if key not in seen:seen[key]=file_identity(path,entry['bytes'])[:2]
    n,h=seen[key];row.update(bytes=n,SHA256=h,inventory_match=n==entry['bytes'] and h==entry['SHA256']);row['issue']=None if row['inventory_match'] else 'CURRENT_IDENTITY_MISMATCH'
   except (OSError,ValueError) as e:row['issue']=type(e).__name__+':'+str(e)
   rows.append(row)
  else:
   kind='TOOLING' if path.is_relative_to(tools) else 'STDLIB_OR_RUNTIME' if any(path.is_relative_to(p) for p in stdlib) else 'NONFILE_OR_ZIP' if not path.is_file() else 'UNKNOWN_EXTERNAL_FILE'
   rows.append(dict(module=name,kind=kind,path=path.as_posix()))
 return rows
def execute(reg,inventory,source_cache_prefix):
 sites=reg['ordered_canonical_sites'];index={f['path'].casefold():f for f in inventory['unique_files']};cache=io.R/'cache/E883/runtime';environment=redirect(cache);fixed_path(sites)
 freeze=io.read('data/metadata/E883_code_freeze.json');read_files=[io.local(p) for p in set(reg['bindings'])|set(freeze['bindings'])|{io.REG,'data/metadata/E883_code_freeze.json',io.BASE+'/launch_permit.json'}]
 # Admit only fixed software/tooling roots and exact metadata, never a corpus root.
 # Loaded selected files still require exact current-index matches below.
 from tools.E883_null_sink import Admission
 sink=Admission();policy=Policy(io.R,[io.R/'cache/E883',io.R/'tmp/E883',io.R/io.BASE],read_roots=[io.R/'tools',*sites],read_files=read_files,null_sink=sink,limits=reg);execution_start=io.now();policy.install()
 result=dict(distribution_metadata=[],primary_imports=[],stage_ledger=[],tokenizer=None,serialization=None,diagnostic=None,module_ledger_diagnostic=None,runtime_probes_completed=False,source_cache_prefix=source_cache_prefix,cache_environment=environment)
 from tools.E883_adapter import VersionSlot
 adapter=None
 try:
  import platform
  adapter=VersionSlot(platform,reg,lambda:policy.current_stage)
  with adapter:
   policy.current_stage='METADATA';result['stage_ledger'].append(dict(stage='METADATA',utc=io.now()));result['distribution_metadata']=metadata(reg)
   imported={}
   for target in reg['primary_imports']:
    policy.current_stage='IMPORT:'+target['module']
    result['stage_ledger'].append(dict(stage='IMPORT_STARTED',module=target['module'],utc=io.now()));module=importlib.import_module(target['module']);imported[target['module']]=module;record_primary(module,target,index,result['primary_imports'])
    result['stage_ledger'].append(dict(stage='IMPORT_COMPLETED',module=target['module'],utc=io.now()))
   policy.current_stage='TOKENIZER';result['stage_ledger'].append(dict(stage='TOKENIZER',utc=io.now()));torch=imported['torch'];torch.set_num_threads(1)
   tokenizer=imported['open_clip'].get_tokenizer(reg['tokenizer_model_name']);tokens=tokenizer(reg['synthetic_tokenizer_strings']);assert str(tokens.device)=='cpu' and str(tokens.dtype)=='torch.int64' and list(tokens.shape)==[5,77]
   result['tokenizer']=dict(model_name=reg['tokenizer_model_name'],shape=list(tokens.shape),dtype=str(tokens.dtype),device=str(tokens.device),IDs=tokens.tolist(),synthetic_strings_only=True)
   policy.current_stage='SERIALIZATION';result['stage_ledger'].append(dict(stage='SERIALIZATION',utc=io.now()));sf=reg['synthetic_safetensors'];tensor=torch.tensor(sf['values'],dtype=torch.float32,device='cpu').contiguous();assert tensor.is_contiguous() and str(tensor.device)=='cpu'
   from safetensors.torch import save_file,load_file
   path=io.BASE+'/run/synthetic_probe.safetensors';assert not io.local(path).exists();save_file({sf['key']:tensor},str(io.local(path)),metadata=sf['metadata']);loaded=load_file(str(io.local(path)),device='cpu');assert set(loaded)=={sf['key']} and str(loaded[sf['key']].dtype)=='torch.float32' and str(loaded[sf['key']].device)=='cpu' and list(loaded[sf['key']].shape)==[2,3] and torch.equal(tensor,loaded[sf['key']])
   result['serialization']=dict(path=path,bytes=io.local(path).stat().st_size,SHA256=io.sha(path),shape=[2,3],dtype='torch.float32',device='cpu',values=loaded[sf['key']].tolist(),roundtrip_equal=True,metadata=sf['metadata']);result['runtime_probes_completed']=True
 except (ImportError,OSError,RuntimeError,ValueError,AssertionError,TypeError,AttributeError,ProcessObservationCap) as e:result['diagnostic']=dict(type=type(e).__name__,message=str(e),last_stage=result['stage_ledger'][-1] if result['stage_ledger'] else None)
 result['adapter']=None if adapter is None else adapter.snapshot()
 policy.current_stage='LOADED_MODULE_ENUMERATION';result['stage_ledger'].append(dict(stage='LOADED_MODULE_ENUMERATION',utc=io.now()))
 try:result['loaded_module_files']=module_files(index,sites)
 except (OSError,RuntimeError,ValueError) as e:result['loaded_module_files']=[];result['module_ledger_diagnostic']=dict(type=type(e).__name__,message=str(e))
 result.update(execution_start_utc=execution_start,process_observations=policy.process_observations,process_observation_overflow_count=policy.process_observation_overflow_count,null_sink_initial=sink.initial,allowed_null_opens=sink.allowed,denied_audit_attempts=policy.denied,allowed_output_open_events=policy.allowed_output_open_events,actual_sys_path=list(sys.path),source_cache_pyc_count=len(list(Path(source_cache_prefix).rglob('*.pyc'))),isolated_no_site_no_bytecode=bool(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode),CPU_only_explicit_tensor_operations_no_model_source_images_or_native=True)
 return result
