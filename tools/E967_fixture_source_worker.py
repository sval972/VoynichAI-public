from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E967_io as io
from tools.E967_qualification_helpers import Opener
from tools.E967_request import acquire
case,out=sys.argv[1:];assert io.local(case).is_relative_to(R/(io.BASE+'/qualification'));o=Opener(io.read(case));acquire(out,o);assert len(o.calls)==1 and o.response.read_calls==0
print('Owned HEAD stub ended, no network or body read.')
