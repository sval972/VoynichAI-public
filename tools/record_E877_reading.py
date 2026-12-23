from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E877_reader import record
from tools import E877_io as io
base,path=sys.argv[1:];assert base==io.BASE+'/reading' and path=='data/metadata/E877_reading_input.json';record(base,path);print('Original E877 derived path summary paired')
