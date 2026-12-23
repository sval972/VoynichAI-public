from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E859_io as io
from tools.E859_reader import record
base,path=sys.argv[1:]
if not io.synthetic(base):assert base.startswith(io.BASE+'/reading/module_') and path.startswith('data/metadata/E859_module_')
else:assert io.local(base).name.startswith('reading_') and io.local(path)==io.local(base)/'input.json'
record(base,path);print('Original E859 source reading paired')
