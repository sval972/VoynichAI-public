from pathlib import Path
import sys,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1031_io as io
from tools.E1031_owned import Opener
from tools.E1031_request import acquire
config,out=sys.argv[1:];assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'));c=io.read(config)
if c.get('failure'):sys.exit(17)
if c.get('deadline'):time.sleep(2)
acquire(out,Opener(c));print('E1031 owned child capture complete; no actual request.')
