from pathlib import Path
import os,sys
CACHE_VARIABLES=['TEMP','TMP','TMPDIR','XDG_CACHE_HOME','TORCH_HOME','TORCH_EXTENSIONS_DIR','HF_HOME','HF_HUB_CACHE','HUGGINGFACE_HUB_CACHE','TRANSFORMERS_CACHE','MPLCONFIGDIR','NUMBA_CACHE_DIR','TORCHINDUCTOR_CACHE_DIR','TRITON_CACHE_DIR','PYTORCH_KERNEL_CACHE_PATH','CUDA_CACHE_PATH']
def redirect(root):
 root=Path(root);root.mkdir(parents=True,exist_ok=True)
 for key in CACHE_VARIABLES:
  path=root/key;path.mkdir(exist_ok=True);os.environ[key]=str(path)
 os.environ.update(PYTHONDONTWRITEBYTECODE='1',CUDA_VISIBLE_DEVICES='',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
 return {key:os.environ[key] for key in CACHE_VARIABLES}
class Policy:
 def __init__(self,project,write_roots,read_roots=(),read_files=(),null_sink=None):
  self.null_sink=null_sink
  self.project=Path(project).resolve();self.write_roots=[Path(p).resolve() for p in write_roots];self.read_roots=[Path(p).resolve() for p in read_roots];self.read_files={Path(p).resolve() for p in read_files};self.denied=[];self.allowed_output_open_events=0
 def deny(self,event,kind,path=None):
  self.denied.append(dict(event=event,kind=kind,path=None if path is None else str(path)));raise PermissionError('E877 audit denied '+kind+': '+event)
 def writable(self,path):return any(path.is_relative_to(root) for root in self.write_roots)
 def readable(self,path):return not path.is_relative_to(self.project) or path in self.read_files or any(path.is_relative_to(root) for root in self.read_roots+self.write_roots)
 def path(self,event,value):
  if isinstance(value,bytes):value=os.fsdecode(value)
  if not isinstance(value,(str,os.PathLike)):self.deny(event,'UNRESOLVED_PATH_OR_FD')
  try:return Path(value).resolve()
  except (OSError,ValueError):self.deny(event,'UNRESOLVED_PATH')
 def audit(self,event,args):
  if event in ['socket.connect','socket.getaddrinfo']:self.deny(event,'NETWORK')
  if event in ['subprocess.Popen','os.system','os.posix_spawn','os.spawn','os.exec']:self.deny(event,'UNOWNED_PROCESS')
  if event=='open':
   value,mode,flags=args;writing=(isinstance(mode,str) and any(c in mode for c in 'wax+')) or isinstance(flags,int) and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
   if isinstance(value,int):
    if writing:self.deny(event,'UNRESOLVED_FD_WRITE')
    return
   path=self.path(event,value)
   if writing:
    if self.null_sink is not None and self.null_sink.allows(value,path):return
    if not self.writable(path):self.deny(event,'OUTSIDE_WRITE',path)
    self.allowed_output_open_events+=1
   elif not self.readable(path):self.deny(event,'UNADMITTED_PROJECT_READ',path)
  elif event in ['os.remove','os.rmdir','os.mkdir','os.chmod','os.utime','os.chdir','os.rename','os.link','os.symlink']:
   indexes=[0,1] if event in ['os.rename','os.link','os.symlink'] else [0]
   for i in indexes:
    path=self.path(event,args[i])
    if not self.writable(path):self.deny(event,'OUTSIDE_MUTATION',path)
 def install(self):sys.addaudithook(self.audit)
