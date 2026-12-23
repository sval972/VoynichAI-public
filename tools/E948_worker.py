from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E948_io as io
role,source,dest,mode=sys.argv[1:];assert role in ['A','B']and mode in ['actual','qualification']
if mode=='actual':io.permit();assert source=='data/metadata/E948_main_spec.json'
else:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,dest])
before=io.sha(source)
try:
 v=io.read(source)
 if mode=='qualification'and type(v)is dict and type(v.get('width'))is type(v.get('height'))is int and v['width']*v['height']>4:raise ValueError('qualification at most four pixels')
 if role=='A':
  from tools.E948_components import solve
 else:
  from tools.E948_components_reference import solve
 result=solve(v);status='COMPLETE'
except(ValueError,TypeError,KeyError,UnicodeError):status='REFUSED';result=None
assert io.sha(source)==before
io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),source_SHA256=before,status=status,result=result))
