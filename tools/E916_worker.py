from pathlib import Path
import sys,hashlib,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,local,decode,now
from tools.E896_common import sha
role,source,dest=sys.argv[1:];assert role in ['producer','reference']
src=local(source);dst=local(dest);synthetic=src.is_relative_to(R/'results/E916/v1/qualification')
assert dst.is_relative_to(R/'results/E916/v1')and not dst.exists()
if not synthetic:
 reg=read('data/metadata/E916_preregistration.json');assert source==reg['sources'][role]['path']and sha(source)==reg['sources'][role]['SHA256']
else:assert dst.is_relative_to(R/'results/E916/v1/qualification')
if role=='producer':from tools.E916_producer import normalize
else:from tools.E916_reference import normalize
raw=src.read_bytes();before=hashlib.sha256(raw).hexdigest();value=None
try:
 if len(raw)>8*2**20:raise ValueError('source byte cap')
 envelope=decode(raw);value=normalize(envelope,role)
 if not synthetic:assert value['source_entity_SHA256']==reg['original_HTML_SHA256']
 status='COMPLETE';error=None
except (ValueError,TypeError,KeyError,UnicodeError,OverflowError,RecursionError)as e:status='NOT_READY_SOURCE_CONTRACT';error=type(e).__name__
write(dest,dict(utc=now(),pid=os.getpid(),role=role,source_path=source,source_bytes=len(raw),source_SHA256=before,
 source_after_SHA256=sha(source),status=status,error_type=error,analysis=value,
 isolated_no_site_no_bytecode=bool(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode),
 no_HTML_reparse_network_paper_native_or_model=True))
print('E916 local derived-witness worker terminal; no source body displayed.')
