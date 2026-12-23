from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E892_reader import record
from tools import E892_io as io
base,path=sys.argv[1:];assert base==io.BASE+'/reading' and path=='data/metadata/E892_reading_input.json';record(base,path);print('Original E892 derived path summary paired')
