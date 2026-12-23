from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E890_reader import record
from tools import E890_io as io
base,path=sys.argv[1:];assert base==io.BASE+'/reading' and path=='data/metadata/E890_reading_input.json';record(base,path);print('Original E890 derived path summary paired')
