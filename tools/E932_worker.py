"""Fresh stdlib actor; own config before hook, no target inputs before hook."""
from pathlib import Path
import sys,os,json,hashlib,struct
R=Path(__file__).resolve().parents[1]
def pairs(items):
 out={}
 for k,v in items:
  if k in out:raise ValueError('duplicate key')
  out[k]=v
 return out
def scalar(x):
 if type(x)is str and any(0xd800<=ord(c)<=0xdfff for c in x):raise ValueError('surrogate')
 if type(x)is list:
  for y in x:scalar(y)
 if type(x)is dict:
  for k,v in x.items():scalar(k);scalar(v)
 return x
def decode(b):return scalar(json.loads(b.decode('utf8'),object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in()).throw(ValueError('nonfinite'))))
def local(p):
 q=(R/p).resolve()
 if not q.is_relative_to(R):raise ValueError('outside project')
 return q
role,case_path,case_sha,dest,mode=sys.argv[1:];assert role in ['A','B']and mode in ['qualification','actual']
raw=local(case_path).read_bytes();assert hashlib.sha256(raw).hexdigest()==case_sha;case=decode(raw)
assert set(case)==set(['metadata_paths','metadata_SHA256','entity_path','expected','audit_probe'])
if mode=='qualification':assert all(local(p).is_relative_to(R/'results/E932/v1/qualification')for p in [case_path,dest,case['entity_path']]+list(case['metadata_paths'].values()))
else:assert case_path=='data/metadata/E932_actual_case.json'and case['entity_path']=='data/images/E045/f80r_original.jpg'and not case['audit_probe']
implementation=R/('tools/E932_'+('producer'if role=='A'else'reference')+'.py');output=local(dest);assert not output.exists()
allowed={local(case_path),implementation.resolve(),Path(__file__).resolve(),local(case['entity_path'])}|{local(p)for p in case['metadata_paths'].values()}
stdlib=(Path(sys.base_prefix)/'Lib').resolve();denied=[];reads=[];writes=[];phase='IMPLEMENTATION'
def hook(event,args):
 if event=='open':
  p=args[0]
  if not isinstance(p,(str,bytes,os.PathLike)):denied.append(dict(event=event,phase=phase,reason='descriptor'));raise PermissionError('descriptor')
  q=Path(os.fsdecode(p)).resolve();m=args[1];flags=args[2];writing=bool((type(m)is str and any(c in m for c in 'wax+'))or(type(flags)is int and flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)))
  ok=q==output if writing else q in allowed or q.is_relative_to(stdlib)
  if not ok:denied.append(dict(event=event,phase=phase,path=str(q),writing=writing));raise PermissionError('unadmitted open')
  if q.is_relative_to(R):(writes if writing else reads).append(dict(path=q.relative_to(R).as_posix(),phase=phase))
 elif event in ['os.listdir','os.scandir','os.system','os.exec']or event.startswith(('socket.','subprocess.','os.spawn')):
  denied.append(dict(event=event,phase=phase));raise PermissionError('unadmitted operation')
sys.addaudithook(hook)
result=None;entity=None;hashes={};status='COMPLETE';error=None
try:
 namespace={'__name__':'E932_'+role,'__file__':str(implementation)}
 source=implementation.read_bytes();exec(compile(source,str(implementation),'exec'),namespace)
 probe=case['audit_probe'];phase='AUDIT_NEGATIVE_CONTROL'
 if probe:
  root=local(case_path).parent
  if probe=='foreign_read':(root/'unadmitted.txt').read_bytes()
  elif probe=='foreign_write':(root/'unadmitted_write.txt').open('x').close()
  elif probe=='cache':(root/'unadmitted.pyc').read_bytes()
  elif probe=='listing':os.listdir(root)
  elif probe=='network':sys.audit('socket.__new__',None,2,1,0)
  elif probe=='process':sys.audit('subprocess.Popen',None,None,None,None)
  else:raise ValueError('probe')
 phase='METADATA';data={};total=0
 for key,path in case['metadata_paths'].items():
  b=local(path).read_bytes();total+=len(b)
  if len(b)>2**21 or total>8*2**20:raise ValueError('metadata cap')
  h=hashlib.sha256(b).hexdigest()
  if h!=case['metadata_SHA256'][key]:raise ValueError('metadata binding')
  hashes[key]=h;data[key]=decode(b)
 phase='ENCODED_ENTITY';entity=namespace['probe'](local(case['entity_path']))
 phase='INTERPRETATION';result=namespace['evaluate'](data,case,hashes,entity)
 phase='METADATA_REHASH'
 for key,path in case['metadata_paths'].items():
  if hashlib.sha256(local(path).read_bytes()).hexdigest()!=hashes[key]:raise ValueError('metadata changed')
except (ValueError,TypeError,KeyError,UnicodeError,OSError)as ex:status='REFUSED';error=type(ex).__name__
phase='WRITE'
with output.open('x',encoding='utf8',newline='\n')as f:
 value=dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),case_SHA256=case_sha,implementation_SHA256=hashlib.sha256(source).hexdigest()if 'source'in locals()else None,status=status,error_type=error,result=result,entity=entity,metadata_hashes=hashes,post_hook_denials=denied,admitted_project_reads=reads,admitted_project_writes=writes,stdlib_and_own_config_startup_before_hook_not_observed=True,post_hook_implementation_loaded_directly_from_source=True,Python_hook_not_OS_isolation=True,no_pixel_entropy_decode_or_view=True)
 json.dump(value,f,ensure_ascii=True,allow_nan=False,indent=2);f.write('\n')
