from pathlib import Path
import os,sys,json,subprocess
R=Path(__file__).resolve().parents[1];mode=sys.argv[1];assert mode in ['normal','stop'];root=R/'results/E1010/v1/qualification/tree_guard_v2';seconds=.2 if mode=='normal'else 30
leaf=subprocess.Popen([sys.executable,'-I','-S','-B','-c','import time;time.sleep('+str(seconds)+')'],cwd=R,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
with (root/(mode+'_child.json')).open('x',encoding='ascii')as f:json.dump(dict(pid=os.getpid(),parent_pid=os.getppid(),child_pid=leaf.pid,mode=mode),f)
leaf.wait(timeout=40);assert leaf.returncode==0
(root/(mode+'_child_completion.txt')).open('x',encoding='ascii').write('Owned child and leaf ended.\n')
