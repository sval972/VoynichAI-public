"""Fresh reader actor; request is owned bookkeeping, arbitrary document paths never opened."""
from pathlib import Path
import sys, os
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools.E1103_pipeline import strict, witness, ascii_json, lexical
assert len(sys.argv)==2
p=sys.argv[1]
assert p.startswith('results/E1103/v1/') and p.endswith('/request.json')
assert '\\' not in p and ':' not in p and all(x not in ('','.','..') for x in p.split('/'))
request=strict((R/p).read_bytes())
record=witness(request)
if record is not None:
    sys.stdout.buffer.write(ascii_json(record)+b'\n')
