from pathlib import Path
import sys,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1000_io as io
role,config,dest=sys.argv[1:];assert role in ['A','B'];c=io.read(config);owned=io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))
assert io.local(dest).is_relative_to(io.local(io.BASE))
if not owned:
 io.permit();assert config==io.BASE+'/actual_config.json'and set(c)=={'raw','original','call'}
fault=c.get('faults',{}).get(role)if owned else None
if fault=='failure':sys.exit(3)
if fault=='deadline':time.sleep(5)
if fault=='missing':sys.exit(0)
raw=io.local(c['raw']).read_bytes();original=io.local(c['original']).read_bytes();assert len(raw)+len(original)<16*2**20
if role=='A':
 from tools.E1000_frame_A import evaluate
else:
 from tools.E1000_frame_B import evaluate
p=evaluate(raw,original,c['call'])
if fault=='disagreement':p['no_URI_or_source_prose_scan']=False
io.write(dest,p);print('E1000 numeric/boolean-only frame actor ended.')
