from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E980_io as io
from tools.E980_qualification_helpers import Opener,pin_for
from tools.E980_request import acquire
case,out=sys.argv[1:];assert io.local(case).is_relative_to(R/(io.BASE+'/qualification'));o=Opener(io.read(case));acquire(out,o);io.write(out+'/owned_pin.json',pin_for(io.read(case)));assert len(o.calls)==1 and o.response.read_calls<=1
print('Owned GET stub ended; no network or article source.')
