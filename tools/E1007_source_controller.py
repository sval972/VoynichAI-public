from pathlib import Path
import sys,os,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1007_io as io
def run(out,owned=False,fixture=None,seconds=120):
 if owned:assert io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))and fixture is not None
 else:io.permit();io.guard('OP_E1007_authorize_call_v1');assert out==io.BASE+'/source_run'and fixture is None and seconds==120
 io.local(out).mkdir(parents=True,exist_ok=False);started=io.now();timeout=False
 cmd=[sys.executable,'-B','-X','utf8',str(R/'tools/E1007_request.py')]if fixture is None else[sys.executable,'-I','-S','-B','-c',fixture]
 with io.local(out+'/stdout.bin').open('xb')as stdout,io.local(out+'/stderr.bin').open('xb')as stderr:
  p=subprocess.Popen(cmd,cwd=R,stdout=stdout,stderr=stderr)
  try:code=p.wait(timeout=seconds)
  except subprocess.TimeoutExpired:p.kill();code=p.wait();timeout=True
 terminal=dict(parent_pid=os.getpid(),child_pid=p.pid,started_utc=started,finished_utc=io.now(),returncode=code,timeout=timeout,child_ended=True,stdout_SHA256=io.sha(out+'/stdout.bin'),stderr_SHA256=io.sha(out+'/stderr.bin'));io.write(out+'/terminal.json',terminal);return terminal
if __name__=='__main__':
 t=run(io.BASE+'/source_run');print('E1007 source controller terminal retained; no source body or private error displayed.');sys.exit(0 if t['returncode']==0 and not t['timeout']else 1)
