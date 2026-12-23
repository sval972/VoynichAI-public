"""Complete fresh-process extraction entry, qualified on owned JSON first."""
from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,write
role,source,dest=sys.argv[1:]
assert role in ['producer','reference']
src=local(source);dst=local(dest)
assert src.is_relative_to(R/'results/E913/v1/qualification') or src==R/'data/raw/annotation_metadata/E913/entity.bin'
assert dst.is_relative_to(R/'results/E913/v1') and not dst.exists()
if role=='producer':from tools.E913_producer import normalize
else:from tools.E913_reference import normalize
b=src.read_bytes();assert len(b)<=2097152
try:metadata=normalize(b);status='ANNOTATION_ROUTE_HTML_METADATA';error=None
except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError)as e:metadata=None;status='NOT_READY';error=type(e).__name__
write(dest,dict(role=role,entity_bytes=len(b),entity_SHA256=hashlib.sha256(b).hexdigest(),
    status=status,error_type=error,metadata=metadata))
