from pathlib import Path
import sys,subprocess,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1085_io as io
s=io.read(io.SPEC);folder=io.BASE+'/qualification';io.local(folder).mkdir(parents=True,exist_ok=False);cmd=[s['BUNDLED'],'-B','-X','utf8',str(R/'tools/E1085_owned_pdf_factory.py')]
with io.local(folder+'/factory_stdout.bin').open('xb')as out,io.local(folder+'/factory_stderr.bin').open('xb')as err:
    child=subprocess.Popen(cmd,cwd=R,env=io.env(),stdout=out,stderr=err,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));code=child.wait(timeout=30)
io.write(folder+'/factory_terminal.json',dict(utc=io.now(),parent_pid=os.getpid(),child_pid=child.pid,command=cmd,returncode=code,child_ended=child.poll()is not None));assert code==0 and child.poll()is not None;assert io.read('data/metadata/E1085_owned_PDF_fixtures.json')['creator_pid']==child.pid
print('E1085 bundled owned PDF factory ended0 with original stdio/terminal/PID; no source calls or parses.')
