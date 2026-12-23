from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E930_io as io
role,source,dest,mode=sys.argv[1:];assert role in ['A','B']and mode in ['qualification','actual']
if mode=='actual':io.permit();assert source=='data/metadata/E930_owned_model.json'
else:assert io.local(source).is_relative_to(R/(io.BASE+'/qualification'))and io.local(dest).is_relative_to(R/(io.BASE+'/qualification'))
before=io.sha(source)
try:
 model=io.read(source)
 if mode=='qualification'and type(model)==dict and type(model.get('width'))==type(model.get('height'))==int and model['width']*model['height']>4:raise ValueError('qualification size')
 if role=='A':
  from tools.E930_energy import solve
  result=solve(model);certs=None
 else:
  from tools.E930_energy_reference import solve
  result,certs=solve(model)
 status='COMPLETE'
except (ValueError,TypeError,KeyError,UnicodeError):status='REFUSED';result=None;certs=None
assert io.sha(source)==before
io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),source_SHA256=before,status=status,result=result,certificates=certs))
