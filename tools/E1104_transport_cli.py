"""Bounded transport commands; source output never placed in a long Windows argv."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1104_transport import *
action=sys.argv[1];phase=sys.argv[2];assert phase in ('qualification','actual')
if action=='chunk':
    assert len(sys.argv)==7
    v=chunk(phase,int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6])
    print(ascii_json(v).decode('ascii'))
elif action=='finish':
    assert len(sys.argv)==4;v=finish(phase,int(sys.argv[3]))
    write(BASE+'/'+phase+'/transport/once_display_intent.json',dict(utc=now(),whole=True,bytes=len(v['output'])))
    sys.stdout.buffer.write(v['output'].encode('ascii'))
else:raise ValueError('action')
