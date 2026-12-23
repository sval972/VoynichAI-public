from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E922_io as io
role,source,dest=sys.argv[1:];assert role in ['producer','reference']and io.local(dest).is_relative_to(R/io.BASE)
reg=io.read(io.REG);synthetic=io.local(source).is_relative_to(R/(io.BASE+'/qualification'))
assert synthetic or source==reg['sources'][role]['path']
if role=='producer':from tools.E922_producer import normalize
else:from tools.E922_reference import normalize
try:
 if io.local(source).stat().st_size>2**20:raise ValueError('source JSON cap')
 envelope=io.read(source)
 if not synthetic and envelope['source_SHA256']!=reg['raw_source_SHA256']:raise ValueError('pinned original source')
 analysis=normalize(envelope,role);status='COMPLETE';error=None
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError)as e:analysis=None;status='NOT_READY_SOURCE_CONTRACT';error=type(e).__name__
io.write(dest,dict(role=role,source=source,source_file_SHA256=io.sha(source),status=status,analysis=analysis,error_type=error))
