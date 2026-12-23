"""Fixed owned/source paths; unchanged qualified binary helper, no text-mode stdout."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1100_io as io
from tools.console_ascii_bytes_v1 import emit
mode=sys.argv[1];assert len(sys.argv)==2 and mode in ['OWNED','ACTUAL']
if mode=='OWNED':
    assert io.verify(io.OWNED);root=io.BASE+'/qualification/binary_window_v1'
else:
    io.inputs();io.guard('OP_E1100_reading_prepare_v1');root=io.BASE+'/reading'
i=io.read(root+'/intent.json');assert i['path']==root+'/common_ascii.txt' and type(i['bytes']) is int and 0<i['bytes']<=24576 and io.local(i['path']).stat().st_size==i['bytes']
def writer(raw):
    n=sys.stdout.buffer.write(raw);sys.stdout.buffer.flush();return n
assert emit(i['path'],i['SHA256'],24576,writer)==i['bytes']
