"""An explicit worker-local compatibility variant, never an OS-truth claim."""
from pathlib import Path
import sys,os,types,hashlib,json,copy
from datetime import datetime,timezone
from tools.E882_producer import capture
class AdapterRefusal(RuntimeError):pass
def now():return datetime.now(timezone.utc).isoformat()
def lexical(path):return os.path.normcase(os.path.abspath(path))
def source_identity(spec):
 path=Path(spec['platform_source_path']);before=path.stat()
 if not path.is_file() or before.st_size!=spec['platform_source_bytes'] or before.st_size>spec['platform_source_cap']:raise AdapterRefusal('REGISTERED_SOURCE_SIZE_OR_FILE')
 with path.open('rb') as stream:body=stream.read(spec['platform_source_cap']+1)
 after=path.stat();digest=hashlib.sha256(body).hexdigest()
 if len(body)!=before.st_size or (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns) or digest!=spec['platform_source_SHA256']:raise AdapterRefusal('REGISTERED_SOURCE_IDENTITY_CHANGED')
 return dict(path=path.as_posix(),bytes=len(body),SHA256=digest,mtime_ns=after.st_mtime_ns)
def function_metadata(fn):
 if type(fn)is not types.FunctionType:raise AdapterRefusal('ORIGINAL_SLOT_NOT_FUNCTION')
 code=fn.__code__;defaults=fn.__defaults__
 expected=('','','',('win32','win16','dos'))
 if type(defaults)is not tuple or defaults!=expected:raise AdapterRefusal('ORIGINAL_DEFAULTS_UNSUPPORTED')
 return dict(name=fn.__name__,module=fn.__module__,filename=code.co_filename,firstline=code.co_firstlineno,argcount=code.co_argcount,kwonly=code.co_kwonlyargcount,parameters=list(code.co_varnames[:code.co_argcount]),defaults=['','','',['win32','win16','dos']])
def caller_metadata(frame):
 module=frame.f_globals.get('__name__');code=frame.f_code;data=dict(module=module,function=code.co_name,filename=code.co_filename,firstline=code.co_firstlineno,line=frame.f_lineno)
 if not all(type(data[k])is str and len(data[k])<=1024 and not any(0xD800<=ord(c)<=0xDFFF for c in data[k]) for k in ['module','function','filename']):raise AdapterRefusal('UNSUPPORTED_CALLER_METADATA')
 return data
class VersionSlot:
 def __init__(self,module,spec,stage,query=None,synthetic=False):
  self.module=module;self.spec=spec;self.stage=stage;self.synthetic=synthetic;self.query=getattr(sys,'getwindowsversion',None) if query is None else query;self.values=None;self.original=None
  self.state=dict(synthetic=synthetic,installed=False,install_utc=None,restore_utc=None,original_function=None,source_before=None,source_after=None,slot_before_exit_is_adapter=None,restored_is_original=False,restore_done=False,events=[],refused_calls=0,overflow_calls=0,lifecycle_errors=[],source_file_edits=0)
 def __enter__(self):
  try:
   if type(self.module)is not types.ModuleType:raise AdapterRefusal('REGISTERED_PLATFORM_MODULE_TYPE')
   self.values=vars(self.module)
   if self.values.get('__name__')!='platform' or type(self.values.get('__file__'))is not str or lexical(self.values['__file__'])!=lexical(self.spec['platform_source_path']) or Path(self.values['__file__']).resolve()!=Path(self.spec['platform_source_path']).resolve():raise AdapterRefusal('REGISTERED_PLATFORM_MODULE_ORIGIN')
   self.original=self.values.get('_syscmd_ver');m=function_metadata(self.original);self.state['original_function']=m
   if not(m['name']=='_syscmd_ver' and m['module']=='platform' and lexical(m['filename'])==lexical(self.spec['platform_source_path']) and m['firstline']==self.spec['original_function_firstline'] and m['argcount']==4 and m['kwonly']==0 and m['parameters']==['system','release','version','supported_platforms']):raise AdapterRefusal('ORIGINAL_FUNCTION_METADATA_MISMATCH')
   self.state['source_before']=source_identity(self.spec)
   if not self.synthetic and (type(self.query)is not types.BuiltinFunctionType or self.query.__name__!='getwindowsversion' or self.query.__module__!='sys'):raise AdapterRefusal('BUILTIN_API_IDENTITY_UNSUPPORTED')
   self.values['_syscmd_ver']=self;self.state['installed']=True;self.state['install_utc']=now();return self
  except (AdapterRefusal,OSError,ValueError,TypeError) as e:
   self.state['lifecycle_errors'].append(dict(stage='ENTER',type=type(e).__name__,reason=e.args[0] if e.args and type(e.args[0])is str else 'BOUNDED_ENTER_REFUSAL'));self.state['restore_done']=True;self.state['restored_is_original']=self.values is not None and self.original is not None and self.values.get('_syscmd_ver')is self.original;self.state['restore_utc']=now();raise AdapterRefusal('ADAPTER_INSTALL_REFUSED') from e
 def __call__(self,*args,**kwargs):
  index=len(self.state['events'])
  if index>=self.spec['adapter_call_cap']+1:self.state['overflow_calls']+=1;self.state['refused_calls']+=1;raise AdapterRefusal('ADAPTER_CALL_CAP_AFTER_REFUSAL')
  event=dict(index=index,utc=now(),pid=os.getpid(),declared_stage=self.stage(),argument_count=len(args),keyword_count=len(kwargs),caller=None,source=None,API=None,API_observation_SHA256=None,returned=None,outcome='STARTED',reason=None,returned_utc=None)
  self.state['events'].append(event)
  try:
   if not self.state['installed'] or self.state['restore_done']:raise AdapterRefusal('ADAPTER_NOT_ACTIVE')
   if index>=self.spec['adapter_call_cap']:self.state['overflow_calls']+=1;raise AdapterRefusal('ADAPTER_CALL_CAP')
   if args or kwargs:raise AdapterRefusal('ONLY_ZERO_ARGUMENT_CALL_PERMITTED')
   if sys.platform!=self.spec['expected_sys_platform']:raise AdapterRefusal('REGISTERED_SYS_PLATFORM_MISMATCH')
   frame=sys._getframe(1)
   try:event['caller']=caller_metadata(frame)
   finally:del frame
   c=event['caller'];s=self.spec
   if not(c['module']==s.get('caller_module','platform') and c['function']==s['caller_function'] and lexical(c['filename'])==lexical(s['platform_source_path']) and c['firstline']==s['caller_firstline'] and c['line']==s['caller_callline']):raise AdapterRefusal('ONLY_REVIEWED_CALLER_LOCATION_PERMITTED')
   event['source']=source_identity(s);api=capture(self.query,s['api_spec']);event['API']=api
   if not api['ready'] or api['query_calls']!=1 or api['diagnostic']is not None:raise AdapterRefusal('BUILTIN_API_OBSERVATION_NOT_READY')
   digest=hashlib.sha256(json.dumps(api['observation'],sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')).hexdigest();event['API_observation_SHA256']=digest
   if digest!=s['expected_API_observation_SHA256'] or api['observation']!=s['expected_API_observation']:raise AdapterRefusal('BUILTIN_API_OBSERVATION_CHANGED')
   triple=api['observation']['named']['platform_version']['value']
   if triple!=s['expected_platform_version']:raise AdapterRefusal('REGISTERED_PLATFORM_VERSION_CHANGED')
   returned=['','','.'.join(str(x) for x in triple)]
   if returned!=s['expected_adapter_return']:raise AdapterRefusal('REGISTERED_RETURN_MISMATCH')
   event.update(returned=returned,outcome='RETURNED',returned_utc=now());return tuple(returned)
  except (AdapterRefusal,OSError,ValueError,TypeError,AttributeError) as e:
   self.state['refused_calls']+=1;event.update(outcome='REFUSED',reason=e.args[0] if e.args and type(e.args[0])is str and len(e.args[0])<=256 else 'BOUNDED_ADAPTER_REFUSAL');raise AdapterRefusal('SCOPED_ADAPTER_REFUSED') from e
 def __exit__(self,typ,value,tb):
  self.state['slot_before_exit_is_adapter']=self.values.get('_syscmd_ver')is self
  try:self.values['_syscmd_ver']=self.original
  finally:self.state['restored_is_original']=self.values.get('_syscmd_ver')is self.original;self.state['restore_done']=True;self.state['restore_utc']=now()
  try:self.state['source_after']=source_identity(self.spec)
  except (AdapterRefusal,OSError,ValueError,TypeError) as e:self.state['lifecycle_errors'].append(dict(stage='EXIT_SOURCE',type=type(e).__name__,reason=e.args[0] if e.args and type(e.args[0])is str else 'BOUNDED_SOURCE_REFUSAL'))
  if not self.state['slot_before_exit_is_adapter'] or not self.state['restored_is_original']:self.state['lifecycle_errors'].append(dict(stage='EXIT_SLOT',type='IDENTITY',reason='SLOT_CHANGED_OR_RESTORE_FAILED'))
  if self.state['lifecycle_errors'] and typ is None:raise AdapterRefusal('ADAPTER_EXIT_OR_SOURCE_REFUSED')
  return False
 def snapshot(self):return copy.deepcopy(self.state)
