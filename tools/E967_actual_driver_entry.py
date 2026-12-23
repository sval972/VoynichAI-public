from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E967_io as io
from tools.E967_driver import run
io.permit();io.guard('OP_E967_build_v1');c=io.read(io.BASE+'/final_config.json');assert c==dict(version='E967_IMMUTABLE_OUTER_V1',source=io.SOURCE,out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json');run(c['source'],c['out'],c['dest'])
