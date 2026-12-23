"""New actual reader entry. Source permission checked before document/runtime callback."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1104_pipeline import *
assert len(sys.argv)==2
p=sys.argv[1]
assert p.startswith(BASE+'/') and p.endswith('/request.json')
assert '\\' not in p and ':' not in p and all(x not in ('','.','..') for x in p.split('/'))
req=strict(local(p).read_bytes());record=witness(req,p)
if record is not None:sys.stdout.buffer.write(ascii_json(record)+b'\n')
