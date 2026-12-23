from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E850_io as io
from tools.E850_reader import record
base,path=sys.argv[1:]
if base==io.BASE+'/reading':assert path=='data/metadata/E850_reading_input.json'
else:assert io.synthetic(base) and io.local(base).name.startswith('reading_') and io.local(path)==io.local(base)/'input.json'
record(base,path);print('Metadata reading return retained')
