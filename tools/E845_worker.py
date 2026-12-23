from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E845_io as io,E845_contract as p,E845_reference as q
mode,rp,out=sys.argv[1:];reg=io.parameters(rp);io.local(out).mkdir(exist_ok=False)
io.write(out+'/start.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),mode=mode,registration_sha256=io.sha(rp)))
rows=(p if mode=='producer' else q).actual(reg)
io.write(out+'/complete.json',dict(utc=io.now(),mode=mode,registration_sha256=io.sha(rp),rows=rows,all_contexts_complete=True));print('contexts complete '+mode)
