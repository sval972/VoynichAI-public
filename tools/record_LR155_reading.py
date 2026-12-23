from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR155_reader import record
from tools import LR155_io as io
base,path=sys.argv[1:];assert base.startswith(io.BASE+'/reading/') or base.startswith(io.BASE+'/qualification/reading_')
record(base,path);print('Reading return retained')
