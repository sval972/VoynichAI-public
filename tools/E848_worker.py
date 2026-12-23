from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E848_io as io
mode,source,dest=sys.argv[1:];assert mode in ['producer','reference']
if mode=='producer':from tools.E848_contract import inspect
else:from tools.E848_reference import inspect
io.write(dest,dict(utc=io.now(),source_sha256=io.sha(source),value=inspect(io.local(source).read_bytes())));print('Offline predicate check ended')
