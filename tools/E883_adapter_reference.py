"""Independent receipt checks: no target imports, no OS version query."""
from pathlib import Path
from datetime import datetime
import hashlib,json,os
def key(p):return os.path.normcase(os.path.abspath(p))
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')).hexdigest()
def instant(v):
 if type(v)is not str:raise ValueError('UTC type')
 t=datetime.fromisoformat(v)
 if t.utcoffset() is None or t.utcoffset().total_seconds()!=0:raise ValueError('UTC zone')
 return t
def verify(state,reg,pid,start,end,stages,synthetic=False):
 errors=[];fresh=None
 try:
  assert type(pid)is int and pid>0 and type(state)is dict and state['synthetic']is synthetic
  a=instant(start);b=instant(end);i=instant(state['install_utc']);r=instant(state['restore_utc']);assert a<=i<=r<=b
  assert state['installed']is True and state['restore_done']is True and state['restored_is_original']is True and state['slot_before_exit_is_adapter']is True and state['source_file_edits']==0 and type(state['source_file_edits'])is int
  assert state['refused_calls']==state['overflow_calls']==0 and not state['lifecycle_errors']
  m=state['original_function'];assert m['name']=='_syscmd_ver' and m['module']=='platform' and key(m['filename'])==key(reg['platform_source_path']) and m['firstline']==reg['original_function_firstline'] and m['argcount']==4 and m['kwonly']==0 and m['parameters']==['system','release','version','supported_platforms'] and m['defaults']==['','','',['win32','win16','dos']]
  path=Path(reg['platform_source_path']);before=path.stat();assert before.st_size==reg['platform_source_bytes']<=reg['platform_source_cap']
  with path.open('rb') as stream:raw=stream.read(reg['platform_source_cap']+1)
  after=path.stat();fresh=dict(path=path.as_posix(),bytes=len(raw),SHA256=hashlib.sha256(raw).hexdigest(),mtime_ns=after.st_mtime_ns)
  assert before.st_size==after.st_size==len(raw) and before.st_mtime_ns==after.st_mtime_ns and fresh['SHA256']==reg['platform_source_SHA256']
  identities=[state['source_before'],state['source_after']];events=state['events'];assert type(events)is list and 1<=len(events)<=reg['adapter_call_cap'];last=i
  for n,e in enumerate(events):
   t=instant(e['utc']);u=instant(e['returned_utc']);assert last<=t<=u<=r;last=u
   assert e['index']==n and type(e['index'])is int and e['pid']==pid and type(e['pid'])is int and e['argument_count']==e['keyword_count']==0 and e['outcome']=='RETURNED' and e['reason']is None
   assert type(e['declared_stage'])is str
   if synthetic and all(type(x)is str for x in stages):assert e['declared_stage']in stages
   else:
    current=None;previous=a
    for row in stages:
     stamp=instant(row['utc']);assert previous<=stamp<=b;previous=stamp
     if stamp<=t:current=('IMPORT:'+row['module']) if row['stage']in ['IMPORT_STARTED','IMPORT_COMPLETED'] else row['stage']
    assert current==e['declared_stage']
   c=e['caller'];assert c['module']==reg.get('caller_module','platform') and c['function']==reg['caller_function'] and key(c['filename'])==key(reg['platform_source_path']) and c['firstline']==reg['caller_firstline'] and c['line']==reg['caller_callline']
   api=e['API'];assert api['ready']is True and type(api['query_calls'])is int and api['query_calls']==1 and api['diagnostic']is None and api['observation']==reg['expected_API_observation'] and e['API_observation_SHA256']==digest(api['observation'])==reg['expected_API_observation_SHA256']
   if not synthetic:assert api['result_object_type']=='sys.getwindowsversion'
   obs=api['observation'];assert set(obs['checks'].values())=={True} and obs['platform_version_and_compatibility_triplet_kept_separate']is True
   seq=obs['sequence'];assert seq['status']=='COMPLETE' and len(seq['items'])==5
   for j,x in enumerate(seq['items']):assert x['status']=='COMPLETE' and x['type']==('builtins.str' if j==4 else 'builtins.int') and (type(x['value'])is str if j==4 else type(x['value'])is int and 0<=x['value']<=2**32-1)
   assert [x['value'] for x in seq['items'][:3]]==reg['expected_compatibility_triplet']
   assert set(obs['named'])==set(reg['api_spec']['named_fields'])
   for name,x in obs['named'].items():
    if x['status']=='UNKNOWN_ABSENT':assert name not in reg['api_spec']['required_named_fields'] and x['type']is None and x['value']is None;continue
    assert x['status']=='COMPLETE'
    if name=='platform_version':continue
    if name=='service_pack':assert x['type']=='builtins.str' and type(x['value'])is str and len(x['value'])<=reg['api_spec']['string_scalar_cap'] and all(ord(c)<55296 or ord(c)>57343 for c in x['value'])
    else:assert x['type']=='builtins.int' and type(x['value'])is int and 0<=x['value']<=2**32-1
    if name in ['major','minor','build','platform','service_pack']:assert x['value']==seq['items'][['major','minor','build','platform','service_pack'].index(name)]['value']
   pv=obs['named']['platform_version'];assert pv['status']=='COMPLETE' and pv['type']=='builtins.tuple' and type(pv['value'])is list and len(pv['value'])==3 and all(type(x)is int and 0<=x<=2**32-1 for x in pv['value']) and pv['value'][0]>0 and pv['value'][2]>0 and pv['value']==reg['expected_platform_version']
   expected=['','','%d.%d.%d'%tuple(pv['value'])];assert e['returned']==expected==reg['expected_adapter_return'];identities.append(e['source'])
  for s in identities:assert key(s['path'])==key(fresh['path']) and type(s['bytes'])is int and s['bytes']==fresh['bytes'] and s['SHA256']==fresh['SHA256'] and type(s['mtime_ns'])is int and s['mtime_ns']==fresh['mtime_ns']
 except (AssertionError,KeyError,ValueError,TypeError,OSError,OverflowError):errors.append('ADAPTER_RECEIPT_OR_FRESH_SOURCE_REFUSED')
 return dict(valid=not errors,errors=errors,fresh_source=fresh,API_query_calls=0,no_target_imports=True,reported_worker_state_and_shared_backend_limit=True)
