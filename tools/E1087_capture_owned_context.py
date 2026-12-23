from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1087_io as io
from tools.E1087_runtime import capture,context
name,dest=sys.argv[1:];assert name==context();io.owned(dest);marker=io.owned(io.BASE+'/owned/marker.bin');assert marker.read_bytes()==b'E1087 OWNED RUNTIME MARKER\n'
io.write(dest,dict(utc=io.now(),creator_pid=os.getpid(),parent_pid=os.getppid(),capsule=capture(),marker_SHA256=io.sha(marker.relative_to(R).as_posix()),source_document_APIs=0));print('E1087 owned '+name+' context captured; zero document APIs.')
