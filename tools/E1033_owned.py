import os,hashlib
from tools import E1033_io as io
def fixture(root,window='OWNED [paper](https://example.invalid/owned.pdf) ',bad=None):
 io.local(root).mkdir(parents=True,exist_ok=False);digest=hashlib.sha256(window.encode()).hexdigest();inputs={}
 for role in ['A','B']:
  p=dict(explicit_tool_or_service_error=False,serialized_return_bytes=len(window.encode())+800,representation='STRING',full_representation_scalars=len(window)+772,full_representation_UTF8_SHA256='0'*64,window_scalars=len(window),window_UTF8_SHA256=digest,window=window,omitted_scalars=772,omitted_UTF8_SHA256='1'*64,complete_admitted_representation=True)
  if bad=='bool_count':p['window_scalars']=True
  if bad=='window_hash':p['window_UTF8_SHA256']='2'*64
  if bad=='available':p['complete_admitted_representation']=False
  path=root+'/'+role+'.json';io.write(path,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),status='COMPLETE',projection=p,error_type=None));inputs[role]=dict(path=path,SHA256=io.sha(path))
 return dict(inputs=inputs,window_UTF8_SHA256=digest,window_scalars=len(window),full_representation_scalars=len(window)+772,omitted_scalars=772)
