from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E952_driver import run
phase,config,out,dest=sys.argv[1:];run(phase,config,out,dest,synthetic=True)
print('Owned E952 qualification driver final retained; no actual source window.')
