from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR155_io as io
from tools.LR155_reference import check_blob
from tools.LR155_entity import retained
i=int(sys.argv[1]);out,raw=sys.argv[2:];r,b=retained(out,raw,i)
try:
 meta,body=check_blob(b,i,out+f'/blob_{i:02}')
 value=dict(ready=True,projection=meta,reference_path=out+f'/blob_{i:02}_reference_document.txt')
except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError) as e:value=dict(ready=False,projection=None,error=type(e).__name__)
io.write(out+f'/blob_{i:02}_audit.json',dict(utc=io.now(),**value));print('Independent pinned file check ended')
