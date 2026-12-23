import subprocess
from tools.E896_common import R
def batches(paths):
 paths=list(paths)
 if len(paths)!=len(set(paths)):raise ValueError('duplicate paths')
 batch=[];size=0
 for p in paths:
  if type(p)is not str or not p or len(p)>1000 or '\0' in p or p.startswith('-'):raise ValueError('path contract')
  if batch and (len(batch)==32 or size+len(p)+3>7000):yield batch;batch=[];size=0
  batch.append(p);size+=len(p)+3
 if batch:yield batch
def verify_committed(paths):
 count=0
 for group in batches(paths):
  tracked=subprocess.run(['git','ls-files','-z','--']+group,cwd=R,capture_output=True,check=True).stdout.decode('utf8').split('\0');assert set(group)<=set(tracked)
  subprocess.run(['git','diff','--quiet','HEAD','--']+group,cwd=R,capture_output=True,check=True);count+=len(group)
 assert count==len(paths)
 return count
