from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR156_io as io
from tools.LR156_reader import receipt
base=io.BASE+'/reading';path='data/metadata/LR156_reading_input.json'
if sys.argv[1:]:
 assert len(sys.argv)==3 and sys.argv[1].startswith(io.BASE+'/qualification/reading_');base,path=sys.argv[1:]
i=io.read(base+'/intent_00.json')
if sys.argv[1:]:assert i['SYNTHETIC'] is True
i['intent_sha256']=io.sha(base+'/intent_00.json');v=receipt(io.read(path),i);v['input_sha256']=io.sha(path);io.write(base+'/return_00.json',v);print('LR156 one reading return retained')
