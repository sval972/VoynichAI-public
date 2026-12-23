from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1087_io as io
from tools.E1087_controls import run
dest=sys.argv[1];io.owned(dest);io.write(dest,dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),**run()));print('E1087 actual-interpreter strict schema/complete gate/zero-callback controls PASS.')
