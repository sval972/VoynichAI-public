from pathlib import Path
import os,sys,json,subprocess
R=Path(__file__).resolve().parents[1];mode=os.environ['E1010_TREE_PROBE_MODE'];assert mode in ['normal','stop'];root=R/'results/E1010/v1/qualification/tree_guard_v2';root.mkdir(parents=True,exist_ok=True)
child=subprocess.Popen([sys.executable,'-I','-S','-B',str(R/'tools/E1010_tree_guard_probe_child_v2.py'),mode],cwd=R,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
with (root/(mode+'_parent.json')).open('x',encoding='ascii')as f:json.dump(dict(pid=os.getpid(),parent_pid=os.getppid(),child_pid=child.pid,mode=mode),f)
child.wait(timeout=40);assert child.returncode==0
(root/(mode+'_parent_completion.txt')).open('x',encoding='ascii').write('Owned parent and descendants ended.\n')
print('Owned lifecycle parent completed; no source data used.')
