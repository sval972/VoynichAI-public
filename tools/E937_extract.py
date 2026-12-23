from pathlib import Path
import sys,hashlib,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E937_io as io
role,source,dest=sys.argv[1:];assert role in ['producer','reference']
assert io.local(source)==io.local(io.RAW)or io.local(source).is_relative_to(R/(io.BASE+'/qualification'))
assert io.local(dest).is_relative_to(R/io.BASE)
if role=='producer':from tools.E937_producer import normalize
else:from tools.E937_reference import normalize
b=io.local(source).read_bytes()
try:m=normalize(b);status='HTML_METADATA';error=None
except(ValueError,TypeError,UnicodeError,OverflowError,RecursionError)as e:m=None;status='NOT_READY_CONTRACT';error=type(e).__name__
io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),source_SHA256=hashlib.sha256(b).hexdigest(),entity_bytes=len(b),status=status,metadata=m,error_type=error))
