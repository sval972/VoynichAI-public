from pathlib import Path
import sys,hashlib,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E939_io as io
role,source,dest=sys.argv[1:];assert role in ['producer','reference']and(source==io.RAW or io.local(source).is_relative_to(R/(io.BASE+'/qualification')))
assert io.local(dest).is_relative_to(R/io.BASE)
if role=='producer':from tools.E939_producer import normalize
else:from tools.E939_reference import normalize
h=hashlib.sha256();parts=[];size=0
with io.local(source).open('rb')as f:
 for b in iter(lambda:f.read(65536 if role=='producer'else 8191),b''):h.update(b);parts.append(b);size+=len(b)
try:v=normalize(b''.join(parts));status='COMPLETE';error=None
except(ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError)as e:v=None;status='NOT_READY_SOURCE_CONTRACT';error=type(e).__name__
io.write(dest,dict(role=role,pid=os.getpid(),parent_pid=os.getppid(),entity_bytes=size,raw_SHA256=h.hexdigest(),status=status,metadata=v,error_type=error))
