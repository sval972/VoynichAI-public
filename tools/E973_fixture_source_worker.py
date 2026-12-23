from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E973_io as io
from tools.E973_qualification_helpers import Opener
from tools.E973_request import acquire
case,out=sys.argv[1:];assert io.local(case).is_relative_to(R/(io.BASE+'/qualification'));o=Opener(io.read(case));acquire(out,o);assert len(o.calls)==1 and o.response.read_calls<=1
print('Owned GET stub ended; no network or article source.')
