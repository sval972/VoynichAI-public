from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1086_io as io
def put(p,t):io.local(p).open('x',encoding='utf8',newline='\n').write(t)
for action,fn in [('freeze','freeze'),('launch','launch'),('final','actual'),('prepare','prepare'),('record','record')]:put('tools/run_E1086_'+action+'_OP.py',"from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1086_lifecycle import "+fn+'\n'+fn+'()\n')
put('tools/close_E1086.py',"from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1086_finish import close\nclose()\n")
put('tools/checkpoint_E1086_OP.py',io.local('tools/checkpoint_E1085_OP.py').read_text().replace('E1085','E1086').replace("'299'","'300'"))
root=io.BASE+'/qualification';io.local(root).mkdir(parents=True,exist_ok=False);put(root+'/.gitattributes','*.pdf -text -diff\n*.bin -text -diff\n')
cmd=[io.read(io.SPEC)['BUNDLED'],'-B','-X','utf8',str(R/'tools/E1086_owned_factory.py')]
with io.local(root+'/factory_stdout.bin').open('xb')as o,io.local(root+'/factory_stderr.bin').open('xb')as e:
    p=subprocess.Popen(cmd,cwd=R,env=io.env(),stdout=o,stderr=e,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));code=p.wait(timeout=30)
io.write(root+'/factory_terminal.json',dict(command=cmd,pid=p.pid,returncode=code,child_ended=p.poll()is not None));assert code==0
print('E1086 entry points and owned fixtures ready; zero actual source text.')
