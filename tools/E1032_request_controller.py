from pathlib import Path
import sys,os,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1032_io as io
from tools.E1010_process_tree_v2 import stop_tree
def launch(source_root,terminal,command=None,timeout=None):
 if command is None:
  io.permit();io.guard('OP_E1032_authorize_call_v1');assert source_root==io.BASE+'/raw' and terminal==io.BASE+'/source_request_terminal.json' and timeout is None
  command=[sys.executable,'-B','-X','utf8',str(R/'tools/E1032_request.py')];timeout=60
 else:assert io.local(source_root).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(terminal).is_relative_to(io.local(io.BASE+'/qualification')) and 0<timeout<=60
 assert io.local(source_root).is_dir() and not list(io.local(source_root).iterdir());timed=False;cleanup=None;stem=terminal[:-5]
 with io.local(stem+'.stdout').open('xb')as stdout,io.local(stem+'.stderr').open('xb')as stderr:
  child=subprocess.Popen(command,cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
  try:code=child.wait(timeout=timeout)
  except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(child,io.local(stem+'_cleanup'));code=child.wait(timeout=2)
 io.write(terminal,dict(utc=io.now(),parent_pid=os.getpid(),child_pid=child.pid,child_ended=child.poll()is not None,returncode=code,timeout=timed,cleanup=cleanup,source_bindings={p.relative_to(R).as_posix():io.sha(p.relative_to(R))for p in io.local(source_root).iterdir()if p.is_file()}));return 0 if code==0 and not timed else 17
if __name__=='__main__':sys.exit(launch(io.BASE+'/raw',io.BASE+'/source_request_terminal.json'))
