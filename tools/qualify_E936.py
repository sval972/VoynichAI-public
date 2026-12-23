from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E936_io as io
io.local(io.BASE+'/qualification').mkdir(parents=True,exist_ok=False)
for name,runtime,limit in [('pixels',io.BUNDLE,120),('observations',io.WORKER,60)]:
 cmd=[runtime,'-I','-B','-X','utf8','tools/qualify_E936_'+name+'.py'];t=io.owned(cmd,io.BASE+'/qualification/'+name+'_controller',limit);io.write(io.BASE+'/qualification/'+name+'_controller_terminal.json',t);assert t['returncode']==0 and t['child_ended']and not t['timeout'],name
assert io.read(io.BASE+'/pixel_qualification.json')['status']==io.read(io.BASE+'/observation_qualification.json')['status']=='PASS'
print('E936 sourcefreepixel+observation fresh qualification PASS; actualsource unopened.')
