from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR161_io as io
from tools.LR161_reader import receipt
base=io.BASE+'/reading';path='data/metadata/LR161_reading_input.json'
if sys.argv[1:]:
 assert len(sys.argv)==3;base,path=sys.argv[1:];assert io.local(base).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(base).name.startswith('reading_') and io.local(path)==io.local(base)/'input.json'
i=io.read(base+'/intent_00.json')
if sys.argv[1:]:assert i['SYNTHETIC']is True
i['intent_sha256']=io.sha(base+'/intent_00.json');v=receipt(io.read(path),i);v['input_sha256']=io.sha(path);io.write(base+'/return_00.json',v);print('LR161 one original reading return retained')
