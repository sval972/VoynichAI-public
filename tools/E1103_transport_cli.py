"""Fixed E1103 original-return transport CLI; no unbounded return argv."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1103_transport import *
assert sys.argv[1] in ('chunk','finish')
if sys.argv[1]=='chunk':
    assert len(sys.argv)==9
    phase,flow=sys.argv[2:4]
    v=chunk(phase,flow,int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]),sys.argv[7])
    assert sys.argv[8]=='OWNED_ONLY'
    print(ascii_json(v).decode('ascii'))
else:
    assert len(sys.argv)==5
    phase,flow,length=sys.argv[2],sys.argv[3],int(sys.argv[4])
    assert phase=='actual' and flow in FLOWS[:3]
    freeze_check()
    v=finish(phase,flow,length,BASE+'/actual/prepared/'+flow+'.display.bin')
    # Emit once only after the complete original and exact receipt exist.
    write(BASE+'/actual/transport/'+flow+'/once_display_intent.json',dict(utc=now(),whole=True,bytes=len(v['output'])))
    sys.stdout.buffer.write(v['output'].encode('ascii'))
