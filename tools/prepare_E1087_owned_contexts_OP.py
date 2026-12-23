from pathlib import Path
import sys,subprocess,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1087_io as io
io.preserved();root=io.BASE+'/owned';io.local(root).mkdir(parents=True,exist_ok=False);io.owned(root+'/marker.bin').open('xb').write(b'E1087 OWNED RUNTIME MARKER\n');io.owned(root+'/.gitattributes').open('x',encoding='ascii').write('*.pdf -text -diff\n*.bin -text -diff\n');s=io.read(io.SPEC)
for name,key in [('controller','base_python'),('bundled','bundled_python'),('factory','bundled_python')]:
    command=[s[key],'-B','-X','utf8',str(R/('tools/E1087_owned_pdf_factory.py'if name=='factory'else'tools/E1087_capture_owned_context.py'))]+([]if name=='factory'else[name,root+'/'+name+'_context.json'])
    with io.owned(root+'/'+name+'_stdout.bin').open('xb')as o,io.owned(root+'/'+name+'_stderr.bin').open('xb')as e:
        p=subprocess.Popen(command,cwd=R,env=io.env(),stdout=o,stderr=e,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));code=p.wait(timeout=20)
    io.write(root+'/'+name+'_terminal.json',dict(command=command,parent_pid=os.getpid(),child_pid=p.pid,returncode=code,child_ended=p.poll()is not None));assert code==0
io.storage();print('E1087 actual-interpreter owned markers/capsules/fixture captured separately; no source document or original worker.')
