"""One complete original-window emission; owned or frozen actual, no content selection."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1105_core import *
assert len(sys.argv)==2 and sys.argv[1] in ('owned','console');kind=sys.argv[1]
capture_root(kind)
if kind=='owned':guard('OP_E1105_qualification_v1')
p=BASE+('/qualification/display.bin' if kind=='owned' else '/run/display.bin')
raw=local(p).read_bytes();assert len(raw)<=17408
write(BASE+'/capture/'+kind+'_emission_intent.json',dict(utc=now(),whole=True,bytes=len(raw),SHA256=sha(p)))
sys.stdout.buffer.write(raw)
