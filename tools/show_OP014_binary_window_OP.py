from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import OP014_io as io
from tools.console_ascii_bytes_v1 import emit
mode=sys.argv[1];assert len(sys.argv)==2 and mode in ['OWNED','ACTUAL'];assert io.verify(io.OWNED if mode=='OWNED' else io.FREEZE)
if mode=='ACTUAL':io.guard('OP_OP014_reading_prepare_v1')
root=io.BASE+('/owned_binary' if mode=='OWNED' else '/reading');i=io.read(root+'/intent.json');assert i['path']==root+'/common_ascii.txt' and type(i['bytes']) is int and 0<i['bytes']<=2048 and io.local(i['path']).stat().st_size==i['bytes']
def writer(raw):n=sys.stdout.buffer.write(raw);sys.stdout.buffer.flush();return n
assert emit(i['path'],i['SHA256'],2048,writer)==i['bytes']
