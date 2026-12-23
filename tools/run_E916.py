from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E916_io as io
from tools.E916_pipeline import run
r=io.read(io.REG);print(run({k:v['path']for k,v in r['sources'].items()},io.BASE+'/run'))
