"""Explicit qualification-only caught-exception report, never an actual math actor."""
from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E948_io as io
role,source,dest=sys.argv[1:];assert role in ['A','B']
assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,dest])
try:raise RuntimeError('Owned qualification exception')
except RuntimeError:io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),source_SHA256=io.sha(source),status='EXCEPTION',result=None))
