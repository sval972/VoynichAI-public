from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E962_io as io
from tools.E962_qualification_helpers import Opener
from tools.E962_request import acquire
case,out=sys.argv[1:];assert io.local(case).is_relative_to(R/(io.BASE+'/qualification'));op=Opener(io.read(case));acquire(out,op);assert len(op.calls)==1
print('Owned fixture source packet complete; no network.')
