from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E955_io as io
from tools.E955_driver import run
io.permit();c=io.read(io.BASE+'/final_config.json');assert c==dict(version='E955_IMMUTABLE_OUTER_V1',source=io.BASE+'/audit_config.json',out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json')
run(c['source'],c['out'],c['dest'])
