from pathlib import Path
import sys,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1002_io as io
from tools.E1002_view import render
role,config,dest=sys.argv[1:];assert role in ['A','B'];c=io.read(config);owned=io.local(config).is_relative_to(io.local(io.BASE+'/qualification'));assert io.local(dest).is_relative_to(io.local(io.BASE));fault=c.get('faults',{}).get(role)if owned else None
if not owned:
 io.permit();assert config==io.BASE+'/actual_config.json'and set(c)=={'raw','original','call'}and c['raw']==io.BASE+'/raw/0.json'and c['original']==io.BASE+'/raw/return_value.json'and c['call']==io.read(io.SOURCE)['call']
if fault=='failure':sys.exit(3)
if fault=='deadline':time.sleep(5)
if fault=='missing':sys.exit(0)
p=None
try:
 if role=='A':
  from tools.E1000_frame_A import parse as decode
  from tools.E1002_frame_A import project
 else:
  from tools.E1000_frame_B import decode
  from tools.E1002_frame_B import project
 if any(io.local(c[k]).stat().st_size>4*2**20 for k in ['raw','original']):raise ValueError('raw cap')
 e=decode(io.local(c['raw']).read_bytes());original=decode(io.local(c['original']).read_bytes())
 if type(e)is not dict or e.get('return_value')!=original:raise ValueError('saved return mismatch')
 p=project(e,c['call']);render(p);status='COMPLETE';error=None
 if fault=='disagreement':p['complete_admitted_representation']=not p['complete_admitted_representation']
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError,OSError,EOFError):p=None;status='CONTRACT_REFUSAL';error='FIXED_DOCUMENTARY_FRAME_OR_VIEW_REFUSAL'
io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=p,error_type=error));print('E1002 independent documentary frame/window actor ended; no source prose printed.')
