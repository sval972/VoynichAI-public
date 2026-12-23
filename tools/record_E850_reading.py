from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E850_io as io
from tools.E850_reader import record
base,path=sys.argv[1:];assert base==io.BASE+'/reading' or base.startswith(io.BASE+'/qualification/reading_');record(base,path);print('Metadata reading return retained')
