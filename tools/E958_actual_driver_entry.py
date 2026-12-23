from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E958_io as io
from tools.E958_driver import run
if __name__=='__main__':
 io.permit();c=io.read(io.BASE+'/final_config.json');assert c==dict(version='E958_IMMUTABLE_OUTER_V1',source=io.BASE+'/raw/0.json',out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json')
 run(c['source'],c['out'],c['dest'])
