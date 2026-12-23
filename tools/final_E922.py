from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E922_io as io
from tools.E922_driver import run
io.permit();r=io.read(io.REG);run({k:v['path']for k,v in r['sources'].items()},io.BASE+'/run',io.BASE+'/independent_audit.json')
print('E922 original separate-metadata named-pointer final retained; no href/body displayed or requested.')
