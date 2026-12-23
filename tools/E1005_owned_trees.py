"""Owned Git-object fixtures only; no provider objects or import-time writes."""
from pathlib import Path
import os,shutil,subprocess,hashlib,json,random
from tools import E1005_io as io
class Oracle:
 def __init__(self):
  self.root=io.local('tmp/E1005_git_oracle_v1');assert not self.root.exists();self.root.parent.mkdir(parents=True,exist_ok=True);self.config=io.local('tmp/E1005_git_oracle_global_empty_v1.config');self.config.open('xb').close();self.git=shutil.which('git');assert self.git;self.calls=[]
  self.env={k:os.environ[k]for k in ['PATH','SystemRoot','WINDIR']if k in os.environ};self.env.update(TEMP=str(io.local('tmp')),TMP=str(io.local('tmp')),GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=str(self.config),GIT_DIR=str(self.root),GIT_OBJECT_DIRECTORY=str(self.root/'objects'))
  p=subprocess.run([self.git,'init','--bare','--object-format=sha1','--template=','--quiet',str(self.root)],cwd=io.R,env=self.env,capture_output=True);assert p.returncode==0,p.stderr.decode('utf8','replace');self.init=dict(returncode=p.returncode,stdout_SHA256=hashlib.sha256(p.stdout).hexdigest(),stderr_SHA256=hashlib.sha256(p.stderr).hexdigest())
 def tree(self,entries):
  parts=[]
  for mode,kind,oid,name in entries:parts.append((mode+' '+kind+' '+oid+'\t').encode('ascii')+name.encode('utf8')+bytes([0]))
  body=b''.join(parts);assert len(body)<=2**20;p=subprocess.run([self.git,'--git-dir='+str(self.root),'mktree','--missing','-z'],input=body,cwd=io.R,env=self.env,capture_output=True);assert p.returncode==0,p.stderr.decode('utf8','replace');oid=p.stdout.decode('ascii').strip();assert len(oid)==40 and all(c in '0123456789abcdef'for c in oid)
  self.calls.append(dict(stdin_bytes=len(body),stdin_SHA256=hashlib.sha256(body).hexdigest(),stdout=p.stdout.decode('ascii'),stderr_SHA256=hashlib.sha256(p.stderr).hexdigest(),returncode=p.returncode));return oid
def blob_id(body):return hashlib.sha1(b'blob '+str(len(body)).encode('ascii')+bytes([0])+body).hexdigest()
def inventory(oracle,leaves=None,empty_dirs=(),seed=0):
 leaves={}if leaves is None else dict(leaves);dirs={''}
 for path in list(leaves)+list(empty_dirs):
  parts=path.split('/');limit=len(parts)if path in empty_dirs else len(parts)-1
  for n in range(1,limit+1):dirs.add('/'.join(parts[:n]))
 assert not set(leaves)&dirs;nodes={};prefix=io.read(io.SOURCE)['git_prefix']
 for path,(mode,body)in leaves.items():
  oid=blob_id(body);kind='commit'if mode=='160000'else'blob';node=dict(path=path,mode=mode,type=kind,sha=oid,url=prefix+('commits/'if kind=='commit'else'blobs/')+oid)
  if kind=='blob':node['size']=len(body)
  nodes[path]=node
 root=None
 for directory in sorted(dirs,key=lambda p:(p.count('/')+(1 if p else 0),p),reverse=True):
  entries=[]
  for path,node in nodes.items():
   parent=path.rsplit('/',1)[0]if'/'in path else''
   if parent==directory:entries.append((node['mode'],node['type'],node['sha'],path.rsplit('/',1)[-1]))
  random.Random(seed+len(directory)).shuffle(entries);oid=oracle.tree(entries)
  if directory:nodes[directory]=dict(path=directory,mode='040000',type='tree',sha=oid,url=prefix+'trees/'+oid)
  else:root=oid
 rows=list(nodes.values());random.Random(seed).shuffle(rows);assert root is not None;return dict(sha=root,url=prefix+'trees/'+root,tree=rows,truncated=False)
def raw(value):return json.dumps(value,ensure_ascii=False,separators=(',',':')).encode('utf8')
