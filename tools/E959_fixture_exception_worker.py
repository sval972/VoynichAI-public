from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E959_io as io
role,source,target=sys.argv[1:];assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,target]);io.write(target,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),source_SHA256=io.sha(source),status='EXCEPTION',result=None))
