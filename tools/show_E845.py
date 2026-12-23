from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E845_io as io
io.verify();base=io.BASE+'/reading';io.local(base).mkdir(exist_ok=False);s=io.read(io.BASE+'/run/summary.json');assert s['stop_reason']=='CONTEXTS_AGREE' and not s['deadline_exceeded']
p=io.BASE+'/run/display.txt';raw=io.local(p).read_bytes();text=raw.decode('utf8',errors='strict');io.scalar(text)
io.write(base+'/intent.json',dict(utc=io.now(),display_path=p,display_sha256=io.sha(p),scalars=len(text),contexts=4,original_attempt_only=True))
print(text,end='')
