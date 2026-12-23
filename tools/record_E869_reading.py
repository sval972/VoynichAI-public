from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E869_io as io
from tools.E869_reader import record
base,path=sys.argv[1:]
if not io.synthetic(base):assert base==io.BASE+'/reading' and path=='data/metadata/E869_reading_input.json'
else:assert io.local(base).name.startswith('reading_') and io.local(path)==io.local(base)/'input.json'
record(base,path);print('Original E869 metadata reading paired')
