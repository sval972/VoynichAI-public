"""Opaque bounded-part capture and complete-original-first receipt."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1105_core import *
assert sys.argv[1] in ('part','finish');kind=sys.argv[2]
if sys.argv[1]=='part':
    assert len(sys.argv)==7;print(ascii_json(part(kind,int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6])).decode())
else:
    assert len(sys.argv)==4;v=finish(kind,int(sys.argv[3]))
    if kind=='managed':print('E1105 original managed typed return retained before ending-clock/envelope; no manual source view.')
    else:
        write(BASE+'/capture/'+kind+'/once_display_intent.json',dict(utc=now(),whole=True))
        sys.stdout.buffer.write(v['output'].encode('ascii'))
