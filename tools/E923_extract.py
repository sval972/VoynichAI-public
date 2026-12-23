from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E923_io as io
role,source,encoding,dest=sys.argv[1:];assert role in ['producer','reference']
assert source==io.RAW or io.local(source).is_relative_to(R/(io.BASE+'/qualification'))
assert io.local(dest).is_relative_to(R/io.BASE)
if role=='producer':from tools.E923_producer import normalize
else:from tools.E923_reference import normalize
b=io.local(source).read_bytes()
try:m=normalize(b,encoding);status='HTML_METADATA';error=None
except(ValueError,TypeError,UnicodeError,OverflowError,RecursionError)as e:m=None;status='NOT_READY_CONTRACT';error=type(e).__name__
io.write(dest,dict(role=role,source_SHA256=hashlib.sha256(b).hexdigest(),entity_bytes=len(b),decoder=encoding,status=status,metadata=m,error_type=error))
